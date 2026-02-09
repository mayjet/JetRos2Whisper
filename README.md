了解。
目的は **① README を実用レベルに全面改訂** と **② Jetson での Git 初期設定ガイド** ですね。
そのまま GitHub に上げて使える品質でまとめます。

---

# ✅ 改訂版 README.md（そのまま使える完全版）

以下を **丸ごと置き換えてOK** です。

---

```markdown
# JetRos2Whisper

Jetson Orin 向け  
ROS2 + OpenAI Whisper を用いた **リアルタイム Speech-to-Text システム**

CUDA を使用し Whisper を高速実行し、ROS2 トピックとして文字起こし結果を配信します。

---

# ✨ Features

- Jetson GPU (CUDA) 対応 Whisper
- Docker + L4T コンテナ
- USBマイク入力対応
- ROS2 Pub/Sub 通信
- リアルタイム音声認識
- Subscriber 接続時のみ録音開始（省電力設計）

---

# 📦 Repository Structure

```bash
JetRos2Whisper
├── docker
│   ├── Dockerfile
│   ├── entrypoint.sh
│   └── requirements.txt
├── ros2_ws
│   └── src
│       └── whisper_ros
│           └── whisper_ros
│               └── whisper_realtime.py
├── scripts
│   ├── build.sh
│   └── run.sh
└── README.md

```

---

# 🖥 Requirements

## Hardware

- Jetson Orin Series
- USB Microphone (ALSA対応)

---

## Software

- JetPack 6.x
- Docker
- NVIDIA Container Runtime

---

# 🚀 Quick Start

## Clone

```bash
git clone https://github.com/mayjet/JetRos2Whisper
cd JetRos2Whisper
```

---

## Build Docker

```bash
chmod +x scripts/build.sh
./scripts/build.sh
```

---

## Run Container

```bash
chmod +x scripts/run.sh
./scripts/run.sh
```

---

## Inside Container

```bash
cd /ros2_ws
colcon build
source install/setup.bash
ros2 run whisper_ros whisper_realtime
```

---

# 📡 ROS2 Topic

```bash
/whisper_realtime_transcript
```

---

## Confirm Output

```bash
ros2 topic echo /whisper_realtime_transcript
```

---

# 🎤 Microphone Setup (Jetson Host)

必ず以下を実行：

```bash
sudo usermod -aG audio $USER
```

ログアウト後に再ログインしてください。

---

# ⚙️ Whisper Model Configuration

Whisper モデルは以下ファイルで設定されています：

[whisper_realtime.py](ros2_ws/src/whisper_ros/whisper_ros/whisper_realtime.py)
```python
class WhisperRealtime(Node):

    def __init__(self):
        ...
        self.model = whisper.load_model("large-v3", device=self.device)
        ...
```


---

## Model Size Selection

### デフォルト

```python
"large-v3"
```

---

### 変更方法

以下を編集：

```python
self.declare_parameter('realtime_model_size', 'base')
```

---

## 利用可能モデル

| Model | 精度 | 速度 | Jetson適性 |
|--------|----------|-----------|----------------|
| tiny | 低 | 超高速 | ◎ |
| base | 中 | 高速 | ◎ |
| small | 中高 | 中速 | ○ |
| medium | 高 | 低速 | △ |
| large-v3 | 最高 | かなり低速 | △ |
| large-v3-turbo | 高 | 中速 | ◎ 推奨 |

---

## ⚠ モデル切替について

Whisper モデルは：

- GPU VRAM 使用量
- 推論遅延
- 認識精度

に大きく影響します。

Jetson AGX Orin 環境では通常：

```python
"large-v3-turbo"
```

が最もバランス良好です。

---

# 🌎 Language Configuration

デフォルト：

```python
"English"
```

変更：

```python
self.declare_parameter('language', 'en')

```

---

### 例


`ja` → 日本語
`en` → 英語
`auto` → 自動検出


---

# 🔊 Audio Configuration

```python
RECORD_SAMPLE_RATE = 48000
CHANNELS = 2
RECORDING_DURATION_SECONDS = 5.0
ENERGY_THRESHOLD = 0.01
```

---

## 無音誤検出対策

```python
ENERGY_THRESHOLD = 0.01
```

を調整してください。

---

# 🐳 Docker GPU Verification

コンテナ内で確認：

```bash
python3 -c "import torch; print(torch.cuda.is_available())"
```
```
True
```

なら正常です。

---

# 🔍 Microphone Debug

```bash
arecord -l
```

---

# 🧠 System Behavior

- Subscriber 接続を検出
- 音声収録開始
- Whisper推論
- ROS2 Topic配信
- Subscriber切断 → 録音停止

---

# 🛠 Troubleshooting

## GPUが使えない

```bash
docker info | grep Runtime
```

---

## 音声入力が取得できない

```bash
arecord -l
```

---

## Whisper誤検出（Thank you など）

- `ENERGY_THRESHOLD` を上げる
- `RECORDING_DURATION_SECONDS` を調整

---

# 📚 Development Notes

Whisperモデルは起動時にダウンロードされます。

キャッシュ保存場所：

```
~/.cache/whisper
```

