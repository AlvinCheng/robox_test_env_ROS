#!/usr/bin
u_disk_floder=$(cd $(dirname $0);pwd)
echo $u_disk_floder
sleep 1
source /home/ninetripod/workspace/Robox/ROS/ws/devel/setup.bash
rosrun rqt_mmi rqt_mmi --factory $u_disk_floder
