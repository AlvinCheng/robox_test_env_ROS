#!/bin/bash
USER='Algo!@Robo#$01%10^18'
if [ -z ${1+x} ]; then
    "No firmware folder specified, exist"
    sleep 10
    exit
fi
SERVER_FIRMWARE_FOLDER=${1}
echo "install rkflash tool"
echo 'Algo!@Robo#$01%10^18' | sudo -S dpkg -i /home/ninetripod/workspace/Robox/ROS/temi_setup/rkflashtool_arm64.deb
sleep 1

adb devices | while read line
do
if [ ! "$line" = "" ] && [ `echo $line |awk '{print $2}'` = "device" ]
then
    tablet_device_name=`echo $line |awk '{print $1}'`
    echo "$tablet_device_name"

    adb -s $tablet_device_name reboot bootloader
    sleep 3

    echo 'Algo!@Robo#$01%10^18' | sudo -S chmod a=rwx -R /dev/bus/usb
    sleep 0.2

    echo 'Algo!@Robo#$01%10^18' | sudo -S rkflashtool n
    sleep 0.2

    rkflashtool w system < ${SERVER_FIRMWARE_FOLDER}/system.img
    sleep 0.2

    rkflashtool w misc < ${SERVER_FIRMWARE_FOLDER}/misc.img
    sleep 0.2

    rkflashtool w kernel < ${SERVER_FIRMWARE_FOLDER}/kernel.img
    sleep 0.2

    rkflashtool w recovery < ${SERVER_FIRMWARE_FOLDER}/recovery.img
    sleep 0.2

    rkflashtool w boot < ${SERVER_FIRMWARE_FOLDER}/boot.img
    sleep 0.2

    rkflashtool w resource < ${SERVER_FIRMWARE_FOLDER}/resource.img
    sleep 0.2

    rkflashtool b
fi
done