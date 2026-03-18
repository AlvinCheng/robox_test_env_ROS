#!/bin/bash
FILE_NAME="DVT1/Tilt/OTA/Tilt_7_32_BL_MD5_216071ce1132ce110f0cfb45724e8f1a.bin"

usage="FW must be specified e.g $0 DVT1/Tilt/OTA/Tilt_7_32_BL_MD5_216071ce1132ce110f0cfb45724e8f1a.bin"
if [ "$#" -ne 1 ] ; then
	echo "$usage"
	exit 0
fi
FILE_NAME=$1
echo ${FILE_NAME}

md5_result=`md5sum ${FILE_NAME}|cut -d ' ' -f1`
#get the last filed string
md5_expected=`echo ${FILE_NAME%.*}| rev| cut -d '_' -f1 | rev`

if [ "${md5_result}" = "${md5_expected}" ]; then
   echo "MD5 checksum passed."
else
   echo "MD5 checksum error."
   exit
fi

###      Algo!@Robo#$01%10^18

echo "Algo!@Robo#\$01%10^18" |sudo -S /etc/init.d/start_robot stop

if [[ ${FILE_NAME} == *"Head"* ]]; then
   # head
   echo +++++++++++++++Start with Head
   sudo /home/ninetripod/workspace/Robox/ROS/temi_setup/HWBootloader.sh -b head -u ${FILE_NAME}
elif [[ ${FILE_NAME} == *"Tilt"* ]]; then
   # Tilt
   echo +++++++++++++++Start with Tilt
   sudo /home/ninetripod/workspace/Robox/ROS/temi_setup/HWBootloader.sh -b tilt -u ${FILE_NAME}
elif [[ ${FILE_NAME} == *"TOF"* ]]; then
   # TOF
   echo +++++++++++++++Start with TOF
   sudo /home/ninetripod/workspace/Robox/ROS/temi_setup/HWBootloader.sh -b tof -u ${FILE_NAME}
elif [[ ${FILE_NAME} == *"MB"* ]]; then
   # Motherboard
   echo +++++++++++++++Start with Motherboard
   sudo echo -ne '\xA5\x00\x05\x10\x00\x00\x46' > /dev/ttyS4
   sudo /home/ninetripod/workspace/Robox/ROS/temi_setup/HWBootloader.sh -b motherboard -u ${FILE_NAME}
fi
