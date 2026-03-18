#!/bin/bash

# check if we have orbbec camera installed
output=`lsusb | grep '2bc5:060e'`

if [ -z "$output" ]; then
  echo "No orbbec camera installed, exit."
  exit 0
else
  echo "Found orbbec camera, continue upgrading program."
fi

SCRIPT_PATH=`dirname "$(realpath $0)"`
OTA_PACKAGE="${SCRIPT_PATH}/Dabai2435_Upgrade"
export LD_LIBRARY_PATH="$LD_LIBRARY_PATH:/home/ninetripod/workspace/Robox/ROS/ws/devel/lib/"
export LD_LIBRARY_PATH="$LD_LIBRARY_PATH:/home/ninetripod/workspace/Robox/ROS/ws/devel/lib/OpenNI2/Drivers" 
exec ${OTA_PACKAGE}