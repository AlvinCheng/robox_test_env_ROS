#!/bin/bash

if [ -z ${1+x} ]; then
    "No latest_robox folder specified, exist"
    sleep 10
    exit
fi
SERVER_FRAMEWORK_FOLDER=${1}

if [ ! -d "${SERVER_FRAMEWORK_FOLDER}" ]; then
    echo "${SERVER_FRAMEWORK_FOLDER} is not a folder?????"
    sleep 10
    exit
fi

ROBOX_PASS='Algo!@Robo#$01%10^18'

# get file in folder
FILE_COUNT=1
FRAMEWORK_MD5="b5e00761dcaf3704331710fae44c1682"
FRAMEWORK_FILE_NAME="b5e00761dcaf3704331710fae44c1682_0.8-180_robox.tar.gz"

#echo $ROBOX_PASS | sudo -S mount -a
if [ -d "${SERVER_FRAMEWORK_FOLDER}" ]; then
    for filename in "${SERVER_FRAMEWORK_FOLDER}"/*; do
        if [ "${FILE_COUNT}" -eq "1" ]; then
            # only execute this once
            FRAMEWORK_FILE_NAME=$(basename "$filename")
            FRAMEWORK_MD5=`echo ${FRAMEWORK_FILE_NAME}|cut -d '_' -f 1`
            echo ${FRAMEWORK_FILE_NAME}
            echo ${FRAMEWORK_MD5}
            FILE_COUNT=2
        else
            echo "Too many files in folder, exist!"
            exit
        fi
    done
else
    echo "Server folder not mounted"
    echo ${SERVER_FRAMEWORK_FOLDER}
    exit
fi

#sudo /etc/init.d/start_robot stop
#sh /home/ninetripod/workspace/Robox/ROS/ws/scripts/killRobot.sh;

echo "Copy robox framework."
cd /tmp/
md5_result=`md5sum ${FRAMEWORK_FILE_NAME}|cut -d ' ' -f1`
if [ "${md5_result}" = "${FRAMEWORK_MD5}" ]; then
    echo "MD5SUM check successfully. no need to download."
else
    echo "MD5SUM check failed, download again."
    rsync -Pv ${SERVER_FRAMEWORK_FOLDER}/${FRAMEWORK_FILE_NAME} /tmp/
    # check the md5sum here
    cd /tmp/
    md5_result=`md5sum ${FRAMEWORK_FILE_NAME}|cut -d ' ' -f1`
    if [ "${md5_result}" = "${FRAMEWORK_MD5}" ]; then
        echo "MD5SUM check successfully. let's continue:"
    else
        echo "MD5SUM check failed, please restart."
        echo ${FRAMEWORK_FILE_NAME}
        rm ${FRAMEWORK_FILE_NAME}
        exit
    fi
fi

# update temi setup
rm ~/workspace/Robox/ROS/ -rf
sync
tar xzvf ${FRAMEWORK_FILE_NAME} -C ~/workspace/Robox/ 
sync 
rm ${FRAMEWORK_FILE_NAME} -vf
sync

echo "===================RESULT====================="
if [ $? -eq 0 ];then
    echo "Finished robox deploying"
else
    echo "Robox deploying Failed"
    exit
fi

echo "=============Setup ENV====================="
cd ~/workspace/Robox/ROS/temi_setup/
# sudo sh temi_setup.sh # do not call this 

echo "1. Clean up workspace"
# Clear workspace
rm -rfv ~/Desktop/deploy_framework.sh
rm -rfv ~/Desktop/clone_test_program.sh
rm -rfv ~/Desktop/rqt_mmi.desktop
rm -rfv ~/automation
rm -rfv ~/bagFiles

rm -rfv ~/Maps
rm -rfv ~/Heights_Maps
rm -rfv ~/heights_mapping_hash
rm -rfv ~/pp_hash_maps
rm -rfv ~/local_obs_hash_depth
rm -rfv ~/local_obs_hash
rm -rfv ~/logs
rm -rfv ~/.ros
echo $ROBOX_PASS | sudo -S rm -rfv ~/robox_backup
rm -rfv ~/workspace/Robox/ROS/mb_fw
rm -rfv ~/workspace/Robox/ROS/tilt_fw
rm -rfv ~/workspace/Robox/ROS/pbled_fw
rm -rfv ~/reset_inmotion_camera.py
rm -rfv ~/ws_backup_OTA.tar.gz
rm -rfv ~/started_ota_process
rm -rfv ~/updates_done
rm -rfv ~/x3399_install_all.sh
rm -rfv ~/x3399_update_config.sh
echo $ROBOX_PASS | sudo -S rm -rfv ~/ws_old_OTA
echo $ROBOX_PASS | sudo -S rm -rfv ~/safe_old_backup
rm -rfv ~/Desktop/good
rm -rfv ~/Desktop/BackuoFolder_OK.txt
rm -rfv ~/Desktop/Robox_OK.txt
rm -rfv /home/ninetripod/temi_tf_sed


echo "disable ntp"
echo $ROBOX_PASS | sudo -S apt remove ntpdate
echo $ROBOX_PASS | sudo -S timedatectl set-ntp false
echo $ROBOX_PASS | sudo -S date --set="2016-02-11 00:00:00"
echo $ROBOX_PASS | sudo -S hwclock --systohc

echo "2. Disable Networking"
echo $ROBOX_PASS | sudo -S systemctl disable NetworkManager.service

echo "3. Setup autostart boot"

echo $ROBOX_PASS | sudo -S rm ~/.config/autostart -rf
echo $ROBOX_PASS | sudo -S rsync start_robox.service /etc/systemd/system/start_robox.service
echo $ROBOX_PASS | sudo -S systemctl enable start_robox.service
sync
#disable autologin
echo $ROBOX_PASS | sudo -S sed -i "s/^autologin/#autologin/" '/etc/lightdm/lightdm.conf.d/autologin.conf'
echo $ROBOX_PASS | sudo -S rm -f '/home/ninetripod/.config/autostart/gnome-terminal.desktop'

echo "3. Setup USB rules"
echo $ROBOX_PASS | sudo -S cp -rfv 99-usb-serial.rules /etc/udev/rules.d/
rsync -a android/ ~/.android/
echo $ROBOX_PASS | sudo -S service udev restart

echo "4. Remove start_robot and Enable backup_boot"
# remove previous version - start robot script
echo $ROBOX_PASS | sudo -S rm /etc/init.d/start_robot

echo "5. disable ntp"
echo $ROBOX_PASS | sudo -S timedatectl set-ntp false
echo $ROBOX_PASS | sudo -S apt remove ntpdate -y
echo $ROBOX_PASS | sudo -S date --set="2016-02-11 00:00:00"
echo $ROBOX_PASS | sudo -S hwclock --systohc

echo "6. Disable Networking"
echo $ROBOX_PASS | sudo -S systemctl disable NetworkManager.service

#uninstall requests
#echo "7. uninstall requests"
#echo $ROBOX_PASS | sudo -S pip uninstall requests -y

sh /home/ninetripod/workspace/Robox/ROS/temi_setup/robox_boot_fix.sh

echo "Finish robox setup"
echo "Finish deploying, now please do what you want with robox."

