import rclpy
from rclpy.node import Node
from std_msgs.msg import String

import whisper
import torch
import numpy as np
import sounddevice as sd
import librosa
import threading
import time
from queue import Queue, Empty


RECORD_SAMPLE_RATE = 48000
CHANNELS = 2
WHISPER_SAMPLE_RATE = 16000
RECORD_DURATION = 5.0
ENERGY_THRESHOLD = 0.01


def find_usb_microphone():
    devices = sd.query_devices()
    for i, dev in enumerate(devices):
        if dev['max_input_channels'] > 0:
            return i, dev['name']
    return None, None


class WhisperRealtime(Node):

    def __init__(self):
        super().__init__('whisper_realtime')

        self.publisher_ = self.create_publisher(
            String,
            'whisper_realtime_transcript',
            10
        )

        self.device_index, device_name = find_usb_microphone()

        if self.device_index is None:
            self.get_logger().error("No microphone detected")
            raise RuntimeError

        self.get_logger().info(f"Using mic: {device_name}")

        self.device = "cuda" if torch.cuda.is_available() else "cpu"

        self.get_logger().info("Loading Whisper model...")
        self.model = whisper.load_model("large-v3", device=self.device)
        self.get_logger().info("Model loaded")

        self.audio_queue = Queue()
        self.stream = None
        self.processing_thread = None
        self.is_active = False

        self.timer = self.create_timer(1.0, self.loop)

    def loop(self):
        subs = self.publisher_.get_subscription_count()

        if subs > 0 and not self.is_active:
            self.start()

        elif subs == 0 and self.is_active:
            self.stop()

    def audio_callback(self, indata, frames, time, status):
        if status:
            self.get_logger().warn(str(status))
        self.audio_queue.put(indata.copy())

    def start(self):
        self.get_logger().info("Subscriber detected → start STT")
        self.is_active = True

        self.stream = sd.InputStream(
            device=self.device_index,
            channels=CHANNELS,
            samplerate=RECORD_SAMPLE_RATE,
            callback=self.audio_callback,
            dtype='float32'
        )

        self.stream.start()

        self.processing_thread = threading.Thread(
            target=self.processing_loop,
            daemon=True
        )
        self.processing_thread.start()

    def stop(self):
        self.get_logger().info("No subscriber → stop STT")
        self.is_active = False

        if self.stream:
            self.stream.stop()
            self.stream.close()

    def processing_loop(self):
        while self.is_active:

            buffer = []
            start = time.time()

            while time.time() - start < RECORD_DURATION:
                try:
                    buffer.append(self.audio_queue.get(timeout=0.1))
                except Empty:
                    continue

            if not buffer:
                continue

            audio = np.concatenate(buffer, axis=0)

            if np.linalg.norm(audio) < ENERGY_THRESHOLD:
                continue

            audio = audio[:, 0]

            resampled = librosa.resample(
                audio,
                orig_sr=RECORD_SAMPLE_RATE,
                target_sr=WHISPER_SAMPLE_RATE
            )

            result = self.model.transcribe(
                resampled,
                language="en",
                fp16=torch.cuda.is_available(),
                no_speech_threshold=0.3,
                condition_on_previous_text=False
            )

            text = result["text"].strip()

            if text:
                msg = String()
                msg.data = text
                self.publisher_.publish(msg)
                self.get_logger().info(text)


def main():
    rclpy.init()
    node = WhisperRealtime()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()


if __name__ == "__main__":
    main()