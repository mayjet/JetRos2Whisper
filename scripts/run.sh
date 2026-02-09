#!/bin/bash

docker run -it \
  # --rm \
    --gpus all \
    --network host \
    --ipc host \
    --privileged \
    --device /dev/snd \
    --device /dev/bus/usb \
    --group-add audio \
    -v $(pwd)/ros2_ws:/ros2_ws \
    jetros2whisper:latest