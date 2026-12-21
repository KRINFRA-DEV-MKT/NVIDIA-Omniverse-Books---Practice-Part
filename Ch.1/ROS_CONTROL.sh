#!/usr/bin/env bash
# ROS 2 Jazzy / Ubuntu 24.04
set -eo pipefail

if [[ ! -r /opt/ros/jazzy/setup.bash ]]; then
    echo "ROS 2 Jazzy 설치를 먼저 확인하세요. /opt/ros/jazzy/setup.bash 파일이 없습니다." >&2
    exit 1
fi
source /opt/ros/jazzy/setup.bash

# 처음 실행할 때만 설치합니다.
if ! ros2 pkg prefix rqt_robot_steering >/dev/null 2>&1; then
    sudo apt-get update
    sudo apt-get install -y ros-jazzy-rqt-robot-steering
    source /opt/ros/jazzy/setup.bash
fi

echo "Isaac Sim에서 Robot.usda를 열고 /World/Robot의 controlMode를 ROS2로 설정한 뒤 Play를 누르세요."
echo "Robot Steering에서 토픽을 /cmd_vel로 설정하고 stamped 체크를 해제하세요 (geometry_msgs/msg/Twist)."
echo "창을 닫기 전에 Stop 버튼으로 로봇을 정지하세요."
exec ros2 run rqt_robot_steering rqt_robot_steering
