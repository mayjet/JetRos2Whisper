FROM nvcr.io/nvidia/l4t-ml:r36.2.0-py3

ENV DEBIAN_FRONTEND=noninteractive

# ----------------------
# ROS2 repository setup
# ----------------------
RUN apt-get update && apt-get install -y \
    curl \
    gnupg \
    lsb-release

RUN curl -sSL https://raw.githubusercontent.com/ros/rosdistro/master/ros.asc \
    | gpg --dearmor -o /usr/share/keyrings/ros-archive-keyring.gpg

RUN echo "deb [arch=$(dpkg --print-architecture) signed-by=/usr/share/keyrings/ros-archive-keyring.gpg] \
http://packages.ros.org/ros2/ubuntu $(lsb_release -cs) main" \
> /etc/apt/sources.list.d/ros2.list


# ----------------------
# Install dependencies
# ----------------------
RUN apt-get update && apt-get install -y \
    ffmpeg \
    git \
    portaudio19-dev \
    libsndfile1 \
    libasound2-dev \
    alsa-utils \
    ros-humble-ros-base \
    python3-colcon-common-extensions \
    && rm -rf /var/lib/apt/lists/*


# ROS環境
RUN echo "source /opt/ros/humble/setup.bash" >> /root/.bashrc

# Python libs
COPY docker/requirements.txt .
RUN pip3 install --no-cache-dir -r requirements.txt

# workspace
WORKDIR /ros2_ws