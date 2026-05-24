# Dockerized SLAM Comparison Project

A ROS Noetic based SLAM comparison project evaluating:

- GMapping SLAM
- Karto SLAM
- Rao-Blackwellized Particle Filter approaches

using Intel Dataset simulations and RViz visualization.

---

## Features

- Dockerized ROS environment
- GMapping implementation
- Karto SLAM implementation
- Occupancy grid mapping
- Trajectory comparison
- RViz visualization
- Reproducible setup across systems

---

## Technologies Used

- ROS Noetic
- Docker
- RViz
- GMapping
- Karto SLAM
- Ubuntu Linux

---

## Project Structure

```text
slam_FYP/
├── Dockerfile
├── src/
├── docs/
├── assets/
└── README.md
```

---

## Build Docker Image

```bash
docker build -t slam-fyp .
```

---

## Allow GUI Access

```bash
xhost +local:docker
```

---

## Run Container

```bash
docker run -it \
  --env="DISPLAY" \
  --volume="/tmp/.X11-unix:/tmp/.X11-unix:rw" \
  slam-fyp
```

---

## Launch SLAM

Inside container:

```bash
source /opt/ros/noetic/setup.bash

source /catkin_ws/devel/setup.bash

roslaunch intel_dataset gmapping.launch
```

---


## Authors

Vivek T
