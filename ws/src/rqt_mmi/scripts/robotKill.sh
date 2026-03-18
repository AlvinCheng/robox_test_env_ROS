#!/bin/bash
function kill_boot_robox_service()
{
    start_robot_pid=`service boot_robox status |grep "start_robot.sh" | grep -o "[0-9]\+"`
    check_revert_version_bash_pid=`service boot_robox status |grep "check_revert_version.bash" | grep -o "[0-9]\+"`
    echo "start_robot_pid: ${start_robot_pid}" 
    echo "check_revert_version_pid: ${check_revert_version_bash_pid}"
    echo 'Algo!@Robo#$01%10^18' |sudo -S kill $start_robot_pid  
    echo 'Algo!@Robo#$01%10^18' |sudo -S kill $check_revert_version_pid
}

kill_boot_robox_service
killall -9 monitor_wd_node;
killall -9 health_monitor_node;
killall -9 pbledmic_node;
killall -9 hector_mapping_node;
killall -9 dynamic_tracking_node;
killall -9 robot_manager_node;
killall -9 led_control_node;
killall -9 depth_node;
killall -9 local_obs_map_node;
killall -9 tf_pub_node;
killall -9 motherboard_node;
killall -9 rt_lidar_to_pc_node;
killall -9 path_plan_node;
killall -9 tilt_node;
killall -9 rt_lidar_node;
killall -9 ground_camera_pub_node;
killall -9 xboxjoy;
killall -9 joy_node;
killall -9 command_parser_node;
killall -9 adb_monitor_node;
killall -9 docking_node;
killall -9 telepresence_audio_node;
killall -9 cartographer_node;
killall -9 cartographer_navigation_map_node;
killall -9 cartographer_occupancy_grid_node;
#framework nodes
killall -9 zmq_transform_tree_node;
killall -9 zmq_transform_manager_node;
killall -9 zmq_rviz_manager_node;
killall -9 zmq_remote_rviz_manager_node;
killall -9 static_transform_publisher;
killall -9 rviz;
#always left behind, kill again
killall -9 ground_camera_pub_node;
killall -9 tf_pub_node;
killall -9 ydlidar_node;
killall -9 tof_bottom_node;
#ros stuff
killall -9 rosmaster;

ps aux | grep rostopic | awk '{print $2}' | xargs kill -9;

killall xterm;

ps aux | grep -i ros;

#rvizmanager stuff
#killall -9 python;
#killall -9 python3;
