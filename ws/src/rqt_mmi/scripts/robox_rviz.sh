#!/bin/bash


source /home/ninetripod/workspace/Robox/ROS/ws/devel/setup.bash
cd /home/ninetripod/workspace/Robox/ROS/ws/

SCRIPT_PATH=`dirname "$(realpath $0)"`
echo ${SCRIPT_PATH}
# killall -9 python
killall roscore
killall rviz

echo "Starting roscore"
roscore &

sleep 2
python /home/ninetripod/workspace/Robox/ROS/ws/res/zmq_framework_debug/static_transform1.py &
python /home/ninetripod/workspace/Robox/ROS/ws/res/zmq_framework_debug/RvizServer1.py tcp://127.0.0.1 > /dev/null &

# python /home/ninetripod/workspace/Robox/ROS/ws/res/zmq_framework_debug/RvizRobot.py 127.0.0.1 > /dev/null &

rviz -d ${SCRIPT_PATH}/../resource/default.rviz &
