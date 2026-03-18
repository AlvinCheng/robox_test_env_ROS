#/usr/bin/env bash
#chmod +x /home/$USER/workspace/Robox/ROS/ws/res/zmq_framework_debug/zmq_echo.sh
#chmod +x /home/$USER/workspace/Robox/ROS/ws/res/zmq_framework_debug/zmq_collect_topics.py
var=$(python /home/$USER/workspace/Robox/ROS/ws/res/zmq_framework_debug/zmq_collect_topics.py)
#D="/scan /scam /Tilt"
#echo $var
alias zmq-echo="python /home/$USER/workspace/Robox/ROS/ws/res/zmq_framework_debug/zmq_echo.py"
complete -W "$var" zmq-echo

