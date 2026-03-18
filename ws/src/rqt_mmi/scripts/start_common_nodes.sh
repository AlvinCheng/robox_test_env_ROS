#!/bin/bash
DEVELOPER=0;
source /home/ninetripod/workspace/Robox/ROS/ws/devel/setup.bash
cd /home/ninetripod/workspace/Robox/ROS/ws/

echo "Detecting camera type..."
/home/ninetripod/workspace/Robox/ROS/temi_setup/detect_camera_type | cat > /home/ninetripod/robot_config/camera_type.txt


echo "bluesea50c" > /home/ninetripod/robot_config/lidar_type.txt
#make sure the base_laser_yaw value always 0.0， Not affected by calibration
sed -i 's/base_laser_yaw=.*/base_laser_yaw=0.0f;/' /home/ninetripod/robot_config/tfConfig.txt

taskset -c 0,1,2 rosrun command_parser command_parser_node                 &
sleep 0.2

taskset -c 0,1,2,3 rosrun  motherboard motherboard_node                      &
sleep 0.2

taskset -c 0,1,2 rosrun tilt tilt_node                                     &
sleep 0.2

taskset -c 4,5 rosrun pbledmic pbledmic_node             &
sleep 0.2

taskset -c 0,1,2 rosrun ground_camera_pub ground_camera_pub_node           &
sleep 0.2

taskset -c 0,1,2 rosrun  lidar lidar_node                          &
sleep 0.2
taskset -c 0,1,2 rosrun tof_bottom tof_bottom_node                      &                             
sleep 0.2
taskset -c 0,1,2,3 rosrun  robot_manager robot_manager_node                             
sleep 4





