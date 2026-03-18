#!/usr/bin/env python
import os
import sys
import subprocess
from time import sleep

ROBOX_ROS_PATH="/home/ninetripod/workspace/Robox/ROS"
UPDATE_FW_DIR="/home/ninetripod/workspace/Robox/ROS/ground_camera_sensor_fw"
if len(sys.argv) > 1:
    GROUND_FW_FILE_PATH=sys.argv[1]
    print "Positional parameter 1 contains something, [GROUND_FW_FILE_PATH] - {}".format(GROUND_FW_FILE_PATH)
else:
    print "Positional parameter 1 is empty,usage like: python upgrade_ground_cam_fw.py ~/workspace/Robox/ROS/ws/src/rqt/resource/latest_fws/53956e234e00bbc9719da83adec7e257_2.5.4.ifw"
    exit()

if os.path.exists(UPDATE_FW_DIR):
    os.system("rm -rf {}".format(UPDATE_FW_DIR))

os.system("mkdir {}".format(UPDATE_FW_DIR))
os.system("cp -rf {} {}".format(GROUND_FW_FILE_PATH,UPDATE_FW_DIR))
os.system("mv {}/*.ifw {}/Groundcam_FW.ifw".format(UPDATE_FW_DIR,UPDATE_FW_DIR))
os.system("source /home/ninetripod/workspace/Robox/ROS/ws/devel/setup.bash;killall -9 monitor_wd_node;killall -9 health_monitor_node;killall -9 ground_camera_pub_node;")

terminal = ['xterm', '-e', 'sleep 10;rm -rf {}'.format(UPDATE_FW_DIR)]
process = subprocess.Popen(terminal, stdout=subprocess.PIPE, stderr=subprocess.PIPE, stdin=subprocess.PIPE)

os.system("{}/ws/devel/lib/ground_camera_pub/ground_camera_pub_node 1".format(ROBOX_ROS_PATH))

'''
command="{}/ws/devel/lib/ground_camera_pub/ground_camera_pub_node 1".format(ROBOX_ROS_PATH)
process = subprocess.Popen(command, stdin=subprocess.PIPE ,stdout=subprocess.PIPE,shell=True)
while True:
    output = process.stdout.readline()
    print output
    if output == '' and process.poll() is not None:
        break
    if "Program finish" in output:
        os.system("rm -rf {}".format(UPDATE_FW_DIR))
'''




