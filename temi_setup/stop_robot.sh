#!/bin/bash

ROBOX_PASS='Algo!@Robo#$01%10^18'

echo "============ 1. Stop boot_robox service firstly. ======"
echo $ROBOX_PASS | sudo -S systemctl stop boot_robox
start_robot_pid=`ps aux | grep "start_robot" | grep -v "grep" | awk '{print $2}'`
check_revert_version_pid=`ps aux | grep "check_revert_version" | grep -v "grep" | awk '{print $2}'`
echo "start_robot_pid: ${start_robot_pid}" 
echo "check_revert_version_pid: ${check_revert_version_pid}"
if [ ! -z "${start_robot_pid}" ]; then
    echo "Kill start_robot: ${start_robot_pid}"
    echo $ROBOX_PASS | sudo -S kill -9 ${start_robot_pid}  
fi
if [ ! -z "${check_revert_version_pid}" ]; then
    echo "Kill check_revert_version_pid: ${check_revert_version_pid}"
    echo $ROBOX_PASS | sudo -S kill -9 ${check_revert_version_pid}
fi

echo 
echo "============ 2. Kill All Running Nodes. ==============="

killall -9 monitor_wd_node;
killall -9 health_monitor_node;
killall -9 pbledmic_node;
killall -9 dynamic_tracking_node;
killall -9 robot_manager_node;
killall -9 led_control_node;
killall -9 depth_track_node;
killall -9 depth_node;
killall -9 local_obs_map_node;
killall -9 motherboard_node;
killall -9 path_plan_node;
killall -9 tilt_node;
killall -9 ground_camera_pub_node;
killall -9 xboxjoy;
killall -9 joy_node;
killall -9 command_parser_node;
killall -9 adb_monitor_node;
killall -9 docking_node;
killall -9 telepresence_audio_node;
killall -9 cartographer_node;
killall -9 navigation_map_node;
killall -9 cartographer_occupancy_grid_node;
#framework nodes
killall -9 rviz;
#always left behind, kill again
killall -9 ground_camera_pub_node;
killall -9 tf_pub_node;
killall -9 lidar_node;
killall -9 tof_bottom_node;
killall -9 relocation_node;
killall -9 zmq_bag_node;
#ros stuff
killall -9 rosmaster;
#rvizmanager stuff
killall -9 python;
killall -9 python3;
killall xterm;
killall -9 charger_board_node;
killall -9 xboxjoy_node;
killall -9 camera_driver_test;
echo "============ 3. Check Leftovers. ======================"
# sleep 1

ps aux | grep -i ros;
