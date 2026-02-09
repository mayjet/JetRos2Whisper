#!/bin/bash
set -e

docker build \
  -t jetros2whisper \
  -f docker/Dockerfile \
  .