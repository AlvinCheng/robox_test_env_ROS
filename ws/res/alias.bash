#!/bin/bash

PASS='Algo!@Robo#$01%10^18'

alias robox='cd ~/workspace/Robox/ROS/ws'
alias kr='bash ~/workspace/Robox/ROS/temi_setup/stop_robot.sh'

#Nodes
alias depth='taskset -c 2,3,4,5 rosrun depth depth_node'
alias manager='taskset -c 0,1,2,3 rosrun robot_manager robot_manager_node'
alias health='taskset -c 0,1,2 rosrun health_monitor health_monitor_node 1'
alias dynamic='taskset -c 0,1,2 rosrun dynamic_tracking dynamic_tracking_node'
alias lidar='taskset -c 0,1,2 rosrun lidar lidar_node'
alias path='taskset -c 0,1,2 rosrun path_plan path_plan_node'
alias tilt='taskset -c 0,1,2 rosrun tilt tilt_node'
alias motherboard='taskset -c 0,1,2,3 rosrun motherboard motherboard_node'
alias parser='taskset -c 0,1,2 rosrun command_parser command_parser_node'
alias ground='taskset -c 0,1,2 rosrun ground_camera_pub ground_camera_pub_node'
alias local_obs='taskset -c 0,1,4,5 rosrun local_obs_map local_obs_map_node'
alias monitorwd='taskset -c 0,1,2 rosrun monitor_wd monitor_wd_node'
alias docking='taskset -c 0,1,2 rosrun docking docking_node'
alias carto='taskset -c 0,1,2,3,4,5 rosrun cartographer_ros cartographer_node -configuration_directory ~/workspace/Robox/ROS/ws/res/slam/ -configuration_basename temi.lua'
alias global='taskset -c 0,1,2 rosrun cartographer_ros navigation_map_node -configuration_directory ~/workspace/Robox/ROS/ws/res/slam/ -configuration_basename temi_mapping.lua'
alias pbled='taskset -c 0,1,2,3,4 rosrun pbledmic pbledmic_node'
alias adbmonitor='taskset -c 0,1,2 rosrun adb_monitor adb_monitor_node'
alias tof='taskset -c 0,1,2 rosrun tof_bottom tof_bottom_node'
alias loc='taskset -c 0,1,2,3,4,5 rosrun relocation relocation_node'
alias charger='taskset -c 0,1,2,3,4,5 rosrun charger_board charger_board_node'

#killnodes
alias kdepth='killall -9 depth_node'
alias kground='killall -9 ground_camera_pub_node'
alias khealth='killall -9 health_monitor_node'
alias kmanager='killall -9 robot_manager_node'
alias kpath='killall -9 path_plan_node'
alias klocal='killall -9 local_obs_map_node'
alias kparser='killall -9 command_parser_node'
alias klidar='killall -9 lidar_node'
alias kmonitor='killall -9 monitor_wd_node'
alias kheights='killall -9 heights_mapping_node'
alias kdocking='killall -9 docking_node'
alias kpbled='killall -9 pbledmic_node'
alias ktilt='killall -9 tilt_node'
alias kmotherboard='killall -9 motherboard_node'
alias kdynamic='killall -9 dynamic_tracking_node'
alias kcarto='killall -9 cartographer_node'
alias kglobal='killall -9 navigation_map_node'
alias kslam='kcarto;kglobal;'
alias kadbmonitor='killall -9 adb_monitor_node'
alias ktof='killall -9 tof_bottom_node'
alias kloc='killall -9 relocation_node'
alias kcharger='killall -9 charger_board_node'

#restart nodes
alias rdepth='reset;kdepth; depth'
alias rground='reset;kground; ground'
alias rhealth='reset;khealth; health'
alias rmanager='kmanager ; manager'
alias rdynamic='kdynamic ; dynamic'
alias rmotherboard='reset; kmotherboard ; motherboard'
alias rpath='reset;kpath;path'
alias rparser='reset;kparser;parser;'
alias rmonitor='reset;kmonitor;monitorwd;'
alias rheights='reset;kheights;heights;'
alias rlocal='reset;klocal;local_obs;'
alias rtilt='reset;ktilt;tilt;'
alias rdocking='reset;kdocking;docking;'
alias rcarto='reset;kcarto;carto;'
alias rglobal='reset;kglobal;global'
alias rlidar='klidar;lidar;'
alias radb='kadbmonitor;adbmonitor;'
alias rpbled='kpbled;pbled;'
alias rtof='ktof;tof;'
alias rloc='kloc;loc;'
alias rcharger='kcharger;charger;'

#zmq_debug
source /home/$USER/workspace/Robox/ROS/ws/res/zmq_framework_debug/zmq_echo_completion.bash
source /home/$USER/workspace/Robox/ROS/ws/res/zmq_framework_debug/zmq_pub_completion.bash

#other shortcuts
alias zmq_record='rosrun zmq_bag zmq_bag_node record'
alias network='echo $PASS | sudo -S service network-manager start'
alias log_cpu_minutes="sh ~/workspace/Robox/ROS/temi_setup/log_cpu_minutes.sh"
alias log_cpu_nonstop="sh ~/workspace/Robox/ROS/temi_setup/log_cpu_minutes.sh"
alias start_robot='bash ~/workspace/Robox/ROS/temi_setup/full_som_launch.sh'
alias stop_robot='echo $PASS | sudo -S sh $HOME/workspace/Robox/ROS/temi_setup/stop_robot.sh'


alias temilog_debug="sed -i 's/info/debug/' ~/workspace/Robox/ROS/ws/res/temi_logger/config.ini; python ~/workspace/Robox/ROS/ws/res/zmq_framework_debug/zmq_pub.py /syscommand generic_lib/nodeCommand \
  \"{'current_state': '', 'time': {'secs': 0, 'nsecs': 0}, 'to_node': 'All Nodes', 'from_node': '', 'subCommand': '', 'command': 're-init logger'}\" -1"

alias estop="python ~/workspace/Robox/ROS/ws/res/zmq_framework_debug/zmq_pub.py /syscommand generic_lib/nodeCommand \
  \"{'current_state': '', 'time': {'secs': 0, 'nsecs': 0}, 'to_node': 'All Nodes', 'from_node': '', 'subCommand': '', 'command': 'estop'}\" -1"
alias lpm_off="python ~/workspace/Robox/ROS/ws/res/zmq_framework_debug/zmq_pub.py /syscommand generic_lib/nodeCommand \
  \"{'current_state': '', 'time': {'secs': 0, 'nsecs': 0}, 'to_node': 'All Nodes', 'from_node': '', 'subCommand': '', 'command': 'Disable LPM Mode'}\" -1"
alias lpm_on="python ~/workspace/Robox/ROS/ws/res/zmq_framework_debug/zmq_pub.py /syscommand generic_lib/nodeCommand \
  \"{'current_state': '', 'time': {'secs': 0, 'nsecs': 0}, 'to_node': 'All Nodes', 'from_node': '', 'subCommand': '', 'command': 'Enable LPM Mode'}\" -1"

alias cal_ground="python ~/workspace/Robox/ROS/ws/res/zmq_framework_debug/zmq_pub.py /syscommand generic_lib/nodeCommand \
  \"{'current_state': '', 'time': {'secs': 0, 'nsecs': 0}, 'to_node': 'All Nodes', 'from_node': '', 'subCommand': '', 'command': 'GROUND_FORCE_TF_CAL'}\" -1"
alias cal_head="python ~/workspace/Robox/ROS/ws/res/zmq_framework_debug/zmq_pub.py /syscommand generic_lib/nodeCommand \
  \"{'current_state': '', 'time': {'secs': 0, 'nsecs': 0}, 'to_node': 'All Nodes', 'from_node': '', 'subCommand': '', 'command': 'HEAD_TF_CAL'}\" -1"
alias ground_off="python ~/workspace/Robox/ROS/ws/res/zmq_framework_debug/zmq_pub.py /syscommand generic_lib/nodeCommand \
  \"{'current_state': '', 'time': {'secs': 0, 'nsecs': 0}, 'to_node': 'All Nodes', 'from_node': '', 'subCommand': '', 'command': 'ground off'}\" -1"
alias ground_on="python ~/workspace/Robox/ROS/ws/res/zmq_framework_debug/zmq_pub.py /syscommand generic_lib/nodeCommand \
  \"{'current_state': '', 'time': {'secs': 0, 'nsecs': 0}, 'to_node': 'All Nodes', 'from_node': '', 'subCommand': '', 'command': 'ground on'}\" -1"
alias head_off="python ~/workspace/Robox/ROS/ws/res/zmq_framework_debug/zmq_pub.py /syscommand generic_lib/nodeCommand \
  \"{'current_state': '', 'time': {'secs': 0, 'nsecs': 0}, 'to_node': 'All Nodes', 'from_node': '', 'subCommand': '', 'command': 'head off'}\" -1"
alias head_on="python ~/workspace/Robox/ROS/ws/res/zmq_framework_debug/zmq_pub.py /syscommand generic_lib/nodeCommand \
  \"{'current_state': '', 'time': {'secs': 0, 'nsecs': 0}, 'to_node': 'All Nodes', 'from_node': '', 'subCommand': '', 'command': 'head on'}\" -1"
alias cliff_off="python ~/workspace/Robox/ROS/ws/res/zmq_framework_debug/zmq_pub.py /syscommand generic_lib/nodeCommand \
  \"{'current_state': '', 'time': {'secs': 0, 'nsecs': 0}, 'to_node': 'All Nodes', 'from_node': '', 'subCommand': '', 'command': 'disable_cliff'}\" -1"
alias cliff_on="python ~/workspace/Robox/ROS/ws/res/zmq_framework_debug/zmq_pub.py /syscommand generic_lib/nodeCommand \
  \"{'current_state': '', 'time': {'secs': 0, 'nsecs': 0}, 'to_node': 'All Nodes', 'from_node': '', 'subCommand': '', 'command': 'enable_cliff'}\" -1"