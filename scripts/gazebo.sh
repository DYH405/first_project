#!/bin/bash

cd ~/ros2_ws
source install/setup.bash

ros2 launch pkg03_gazebo_20260814 gazebo_test.launch.py &

sleep 3


ros2 launch nav2_bringup bringup_launch.py \
  use_sim_time:=True \
  map:=/home/robot/ros2_ws/src/pkg03_gazebo_20260814/maps/my_map.yaml \
  params_file:=/home/robot/ros2_ws/src/pkg03_gazebo_20260814/config/nav2_params.yaml &

sleep 3

ros2 run rviz2 rviz2 \
  -d /opt/ros/humble/share/nav2_bringup/rviz/nav2_default_view.rviz \
  --ros-args -p use_sim_time:=true &

wait