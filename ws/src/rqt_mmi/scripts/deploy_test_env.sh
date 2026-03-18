#!/usr/bin/env bash
#test modes definition
TEST_MODE_UDISK_OFFLINE="udisk_offline"
TEST_MODE_FACTORY="factory"
TEST_MODE_OFFICE="office"

echo "========DEPLOY TEST ENV=========="
#echo 'Algo!@Robo#$01%10^18' |sudo -S mount -a
if [ "$1" != "" ]; then
    echo "Positional parameter 1 contains something, [office, factory,udisk_offline] - $1"
    TEST_MODE=$1
else
    echo "Positional parameter 1 is empty"
    exit
fi

#LOCAL_TEST_ENV_VERSION=`awk 'NR==1{print}' /home/ninetripod/workspace/Robox/ROS/ws/version`
ROBOX_PASS='Algo!@Robo#$01%10^18'

# setup env
# new atp env no start_robot
# echo 'Algo!@Robo#$01%10^18' |sudo -S cp /home/ninetripod/workspace/Robox/ROS/temi_setup/start_robot /etc/init.d/

#echo "local version: ${LOCAL_TEST_ENV_VERSION}"
if [ "${TEST_MODE}" = "${TEST_MODE_OFFICE}" ];then
    REMOTE_TEST_ENV_FOLDER="/media/ninetripod/OFF_SERVER"
    echo "test mode office - ${REMOTE_TEST_ENV_FOLDER}"
elif [ "${TEST_MODE}" = "${TEST_MODE_UDISK_OFFLINE}" ]; then
    REMOTE_TEST_ENV_FOLDER="/media/ninetripod/ATP/latest_robox"
    echo "test mode udisk_offline - ${REMOTE_TEST_ENV_FOLDER}"
else
    REMOTE_TEST_ENV_FOLDER="/mnt/FactoryShare/temi_share"
    #REMOTE_TEST_ENV_FOLDER="/mnt/FactoryShare/latest_robox"
    #REMOTE_TEST_ENV_FOLDER="/media/ninetripod/ATP/latest_robox"
    echo "test mode factory - ${REMOTE_TEST_ENV_FOLDER}"
    #echo 'Algo!@Robo#$01%10^18' |sudo -S mount -a
fi

if [ -d "${REMOTE_TEST_ENV_FOLDER}" ]; then
    # just in case last time sync failed
    notify-send "begning rk_sync!"
    #update 99-usb-serial.rules
    #rsync -avz --delete ${REMOTE_TEST_ENV_FOLDER}/Robox/ROS ~/workspace/Robox/
    notify-send "finished rk_sync!"

            
    echo "1. Setup autostart boot"
    echo $ROBOX_PASS | sudo -S rm ~/.config/autostart -rf
    #rsync -avz /home/ninetripod/workspace/Robox/ROS/temi_setup/autostart ~/.config/
    sync

    echo "2. Setup USB rules"
    #echo $ROBOX_PASS | sudo -S cp -rfv lidar_serial.rules /etc/udev/rules.d/
    echo $ROBOX_PASS | sudo -S service udev restart

    echo "3. Remove start_robot and Enable backup_boot"
    # remove previous version - start robot script
    #echo $ROBOX_PASS | sudo -S rm /etc/init.d/start_robot

    # create a new script, modify it's content, setup permissions
    echo $ROBOX_PASS | sudo -S touch /etc/init.d/backup_boot
    echo $ROBOX_PASS | sudo -S cp /home/ninetripod/workspace/Robox/ROS/temi_setup/backup_boot /etc/init.d/backup_boot
    cd /etc/init.d/
    echo $ROBOX_PASS | sudo -S chmod 775 backup_boot
    echo $ROBOX_PASS | sudo -S chown root:root backup_boot

    # enable this script to start at boot
    echo $ROBOX_PASS | sudo -S update-rc.d backup_boot defaults
    echo $ROBOX_PASS | sudo -S update-rc.d backup_boot enable

    #check robot_config
    FILED_LINES_COUNTER=0
    FILED_BACK_RANGE_KEY_WORD='base_back_range'
    EXPECTED_LINES=18
    file_name='/home/ninetripod/robot_config/tfConfig.txt'
    while read line
    do
        if [[ $line == *$FILED_BACK_RANGE_KEY_WORD* ]];
        then
            echo $line
            let FILED_LINES_COUNTER+=1
        fi
    done < $file_name
    echo $FILED_LINES_COUNTER
    if [ "$FILED_LINES_COUNTER" -eq "$EXPECTED_LINES" ];then
        #rm old motherboard test enviroment
        # rm -rf /home/ninetripod/workspace/Robox
        notify-send "latest test Env!"
    else
        echo "test----"
        #rsync -avz ${REMOTE_TEST_ENV_FOLDER}/ros_test_env/latest/robot_config/tfConfig.txt     ~/robot_config/tfConfig.txt
    fi
    sync

     #edit robot_config.txt file here according tablet model
    model_name=`adb shell getprop ro.build.fingerprint`
    echo $model_name
    KEY_WORD_FOR_V3_TABLET="rk3399"
    if [ ! -f '/home/ninetripod/temi_tf_sed' ]; then
        if [[ "$model_name"==*"$KEY_WORD_FOR_V3_TABLET"* ]]; then
            echo "V3 robot, modify config file."
            sed -i 's/base_groundCam_y=.*/base_groundCam_y=0.0f;/' /home/ninetripod/robot_config/tfConfig.txt
            sed -i 's/tilt_depth_cam_y=.*/tilt_depth_cam_y=0.0f;/' /home/ninetripod/robot_config/tfConfig.txt
            sed -i 's/tilt_depth_cam_yaw=.*/tilt_depth_cam_yaw=0.0f;/' /home/ninetripod/robot_config/tfConfig.txt
            sed -i 's/tilt_depth_cam_pitch=.*/tilt_depth_cam_pitch=0.0f;/' /home/ninetripod/robot_config/tfConfig.txt
            sleep 0.5
            touch /home/ninetripod/temi_tf_sed
        fi
    fi
else
    echo "${REMOTE_TEST_ENV_FOLDER} Does NOT exists!!!!!!!!!"
fi
