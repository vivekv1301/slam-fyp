FROM ros:noetic

SHELL ["/bin/bash", "-c"]

# Install required packages
RUN apt-get update && apt-get install -y \
    python3-pip \
    git \
    nano \
    ros-noetic-slam-gmapping \
    ros-noetic-navigation \
    ros-noetic-rviz \
    ros-noetic-tf \
    libsuitesparse-dev \
    && rm -rf /var/lib/apt/lists/*

# Create workspace
RUN mkdir -p /catkin_ws/src

# Copy source files
COPY ./src /catkin_ws/src

WORKDIR /catkin_ws

# Build workspace
RUN source /opt/ros/noetic/setup.bash && \
    catkin_make

# Source ROS automatically
RUN echo "source /opt/ros/noetic/setup.bash" >> ~/.bashrc
RUN echo "source /catkin_ws/devel/setup.bash" >> ~/.bashrc

CMD ["bash"]
