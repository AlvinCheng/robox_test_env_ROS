#!/bin/bash

SCRIPT_PATH=`dirname "$(realpath $0)"`

OTA_PACKAGE="${SCRIPT_PATH}/linux_kernel_ota.tar.bz2"
OTA_FILE="/tmp/ota-4ca6aa2e2ce88f719c693cd2c4d2b818.img"
OTA_FILE_MD5="4ca6aa2e2ce88f719c693cd2c4d2b818"

echo "Script path: ${SCRIPT_PATH}"

old_linux_sdk_version='#112 SMP PREEMPT Fri Apr 3 10:54:13 CST 2020'
new_linux_sdk_version='#100 SMP Fri Aug 6 09:10:07 CST 2021'

function print_changelogs() {
cur_linux_sdk_version="$1"
echo  
echo "   _______________   "
echo "  |  ___________  |  "
echo "  | | HEY TEMI  | |  "
echo "  | |           | |  "
echo "  | |  make it  | |  "
echo "  | |   FuNkY   | |  "
echo "  | |___________| |  "
echo "  |_______________|  "
echo "     |        |      "
echo "     |\      /|      "
echo "     | ------ |      "
echo "     |        |      "
echo "     |        |      "
echo "    _|__|/ \|_|_     "
echo "   / ********** \    "
echo " /  ************  \  "
echo "-------------------- "
echo 
echo "Updating SOM Image to version 1.9"
echo "1. DDR compatibility"
echo "2. GPU driver updated"
echo "3. IPC enabled"
echo "4. MQUEUE enabled"
echo "5. Remove rockchip keyboard in kernel"
echo "6. Print index of uart when has overrun "
echo "7. UART4 running without work queue"
echo "8. ota fireware exclude loader"
echo "9. new mb don't upgrade old fw"
echo "Use 'uname -v' to check your version"
echo "$cur_linux_sdk_version"
echo "-------------------------------------------"
}

function old_linux_sdk_upgrade() {
# extract ota file
tar xjvf ${OTA_PACKAGE} -C /tmp/

if [ -f "${OTA_FILE}" ]; then
    # check the md5sum of update file
    md5_result=`md5sum ${OTA_FILE} |cut -d ' ' -f1`
    if [ "${md5_result}" = "${OTA_FILE_MD5}" ]; then
        echo "FILE extracted, MD5SUM check successfully, continue."
    else
        echo "FILE extracted, MD5SUM check failed, exit with failure."
        exit 1
    fi
else
    echo "FILE ${OTA_FILE} not exist"
    exit 1
fi

ROBOX_PASS='Algo!@Robo#$01%10^18'

echo "----"
echo "Read out current image and try comparing md5"
echo ${ROBOX_PASS} | sudo -S dd if=/dev/mmcblk1 of=/tmp/readout.img skip=8192 bs=512 count=172032 conv=sync
md5_result=`md5sum /tmp/readout.img |cut -d ' ' -f1`

if [ "${OTA_FILE_MD5}" != "${md5_result}" ]; then
    # do the update
    echo "start upgrading"
    
    echo ${ROBOX_PASS} | sudo -S dd if=${OTA_FILE} of=/dev/mmcblk1 seek=8192 bs=512 count=172032 conv=sync
    sync
    echo "Flashed, check upgraded file."
    echo ${ROBOX_PASS} | sudo -S dd if=/dev/mmcblk1 of=/tmp/readout.img skip=8192 bs=512 count=172032 conv=sync
    sync
    # md5sum /tmp/readout.img
    md5_result=`md5sum /tmp/readout.img |cut -d ' ' -f1`
    echo "----"
    if [ "${md5_result}" = "${OTA_FILE_MD5}" ]; then
        echo "IMAGE read back, MD5SUM check successfully"
        # change SOM version file
        sed -i 's/Version.*/Version=1.10/' ~/Desktop/Image_Version
        sync
        echo "----"
        echo "Upgrade successfully, now you need to reboot!!!"
        exit 0
    else
        echo "IMAGE read back, MD5SUM check failed, OMGGGG....."
        # No Idea what we should do except run the script again?
        exit 1
    fi
else
    echo "----"
    echo "New kernel already, let's go!!"
    exit 0
fi
}

function new_linux_sdk_upgrade() {
    echo "Do nothing!"
}

function main() {
    if [ `uname -r` = "4.4.52" ]; then
      echo "Start upgrade old fw"
      old_linux_sdk_upgrade
      print_changelogs ${old_linux_sdk_version}
    else
      echo "Start upgrade new fw"
      new_linux_sdk_upgrade
      print_changelogs ${new_linux_sdk_version}
    fi
}

main $@
