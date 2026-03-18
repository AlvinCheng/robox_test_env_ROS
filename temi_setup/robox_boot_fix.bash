#!/bin/bash

ROBOT_BOOT_FIX_VESION="1.3"

ROBOX_PASS='Algo!@Robo#$01%10^18'

CURRENT_USER="$USER"
if [ -d "/home/ninetripod" ]; then
  CURRENT_USER="ninetripod"
else
  if [ -d "/home/ubuntu" ]; then
    CURRENT_USER="ubuntu"
  else
    echo "It should not enter here!!! Existing..."
    exit 0
  fi
fi
echo "Current user is ${CURRENT_USER}"

HOME_FOLDER="/home/${CURRENT_USER}"
ROBOX_PATH="${HOME_FOLDER}/workspace/Robox/ROS/ws"
STARTUP_SCRIPTS_PATH="${HOME_FOLDER}/startup_scripts/"
ROBOT_CONFIG_DIR="${HOME_FOLDER}/robot_config"
SN_NUMBER=$(cat ${ROBOT_CONFIG_DIR}/name.txt)
echo "Robot Serial Number: ${SN_NUMBER}"

NEW_UPDATE_ROBOX_FOLDER=$(find ${ROBOX_PATH}/new_updates/ -name \*robox\* -type d)

if [ ! -d "$NEW_UPDATE_ROBOX_FOLDER" ]; then
  # if fix script is not running from OTA
  TEMI_SETUP_FOLDER="${ROBOX_PATH}/../temi_setup"
else
  # if script is running from OTA procedure
  TEMI_SETUP_FOLDER="${NEW_UPDATE_ROBOX_FOLDER}/temi_setup"
fi
echo "Use Setup Folder: ${TEMI_SETUP_FOLDER}"

echo "====== Moving files to startup_scripts folder"
if [ ! -d "${STARTUP_SCRIPTS_PATH}" ]; then
  mkdir ${STARTUP_SCRIPTS_PATH}
fi

#move revert script and start_robot script to home folder
echo $ROBOX_PASS | sudo -S cp -fv ${TEMI_SETUP_FOLDER}/check_revert_version.bash ${STARTUP_SCRIPTS_PATH}/
echo $ROBOX_PASS | sudo -S cp -fv ${TEMI_SETUP_FOLDER}/start_robot.sh ${STARTUP_SCRIPTS_PATH}/
echo $ROBOX_PASS | sudo -S cp -fv ${TEMI_SETUP_FOLDER}/stop_robot.sh ${STARTUP_SCRIPTS_PATH}/

#echo $ROBOX_PASS | sudo -S sed -i "s/^#autologin/autologin/" '/etc/lightdm/lightdm.conf.d/autologin.conf'
cp -fv ${TEMI_SETUP_FOLDER}/.bashrc ${HOME_FOLDER}/
rsync -av ${TEMI_SETUP_FOLDER}/android/ ${HOME_FOLDER}/.android/
sync

# check robot model, in serial number, the 3rd number is presenting s1 or platform
echo
echo "====== Start Deal with configurations."
MODEL_TYPE="S1"
MODEL_ROBOT_CONFIG_DIR=${TEMI_SETUP_FOLDER}/s1_robot_config
  # history stuff for detecting camera type

echo "Sync configuration files:"
echo $ROBOX_PASS | sudo -S cp -fv ${MODEL_ROBOT_CONFIG_DIR}/smp_affinity_assign.sh ${STARTUP_SCRIPTS_PATH}/
cp -fv ${MODEL_ROBOT_CONFIG_DIR}/robox_nodes_config.yaml ${ROBOT_CONFIG_DIR}/
cp -fv ${MODEL_ROBOT_CONFIG_DIR}/local_obs_map.yaml ${ROBOT_CONFIG_DIR}/
cp -fv ${MODEL_ROBOT_CONFIG_DIR}/head_camera.yaml ${ROBOT_CONFIG_DIR}/
cp -fv ${MODEL_ROBOT_CONFIG_DIR}/ground_camera.yaml ${ROBOT_CONFIG_DIR}/
cp -fv ${MODEL_ROBOT_CONFIG_DIR}/ground_camera_no_stairs.yaml ${ROBOT_CONFIG_DIR}/
cp -fv ${MODEL_ROBOT_CONFIG_DIR}/ground_camera_no_obstacles.yaml ${ROBOT_CONFIG_DIR}/
cp -fv ${MODEL_ROBOT_CONFIG_DIR}/ground_camera_no_stairs_no_obstacles.yaml ${ROBOT_CONFIG_DIR}/
cp -fv ${MODEL_ROBOT_CONFIG_DIR}/lidar_config.yaml ${ROBOT_CONFIG_DIR}/
cp -fv ${MODEL_ROBOT_CONFIG_DIR}/dock_config.yaml ${ROBOT_CONFIG_DIR}/
cp -fv ${MODEL_ROBOT_CONFIG_DIR}/dynamic_tracking_config.yaml ${ROBOT_CONFIG_DIR}/
sync
echo $ROBOX_PASS | sudo -S rm -fv /etc/udev/rules.d/lidar_serial.rules
echo $ROBOX_PASS | sudo -S cp -fv ${MODEL_ROBOT_CONFIG_DIR}/99-usb-serial.rules /etc/udev/rules.d/99-usb-serial.rules
echo $ROBOX_PASS | sudo -S udevadm control --reload-rules
echo $ROBOX_PASS | sudo -S udevadm trigger

# TODO: add version check here maybe?
if [ ! -s "${ROBOT_CONFIG_DIR}/tfConfig.txt" ]; then
  echo "Sync ${ROBOT_CONFIG_DIR}/tfConfig.txt"
  cp -fv ${MODEL_ROBOT_CONFIG_DIR}/tfConfig.txt ${ROBOT_CONFIG_DIR}/
fi

CURRENT_RM_CONFIG_VERSION=`head -1 ${ROBOT_CONFIG_DIR}/rm_config.yaml | cut -d " " -f 3`
NEW_RM_CONFIG_VERSION=`head -1 ${MODEL_ROBOT_CONFIG_DIR}/rm_config.yaml | cut -d " " -f 3`
if [ ! -s "${ROBOT_CONFIG_DIR}/rm_config.yaml" ] || [ "${CURRENT_RM_CONFIG_VERSION}" != "${NEW_RM_CONFIG_VERSION}" ]; then
  echo "Sync ${ROBOT_CONFIG_DIR}/rm_config.yaml"
  cp -fv ${MODEL_ROBOT_CONFIG_DIR}/rm_config.yaml ${ROBOT_CONFIG_DIR}/
fi

CURRENT_ROBOT_MODEL_VERSION=`head -1 ${ROBOT_CONFIG_DIR}/robot_model.yaml | cut -d " " -f 3`
NEW_ROBOT_MODEL_VERSION=`head -1 ${MODEL_ROBOT_CONFIG_DIR}/robot_model.yaml | cut -d " " -f 3`
if [ ! -s "${ROBOT_CONFIG_DIR}/robot_model.yaml" ] || [ "${CURRENT_ROBOT_MODEL_VERSION}" != "${NEW_ROBOT_MODEL_VERSION}" ]; then
  echo "Sync ${ROBOT_CONFIG_DIR}/robot_model.yaml"
  cp -fv ${MODEL_ROBOT_CONFIG_DIR}/robot_model.yaml ${ROBOT_CONFIG_DIR}/
fi
sync

echo
echo "====== Check BOOT"
echo "Fixing boot_robox..."
# create a new script, modify it's content, setup permissions
echo $ROBOX_PASS | sudo -S touch /etc/init.d/boot_robox
echo $ROBOX_PASS | sudo -S rsync ${TEMI_SETUP_FOLDER}/boot_robox /etc/init.d/boot_robox
echo $ROBOX_PASS | sudo -S sed -i "s/temi_fake_user/${CURRENT_USER}/g" /etc/init.d/boot_robox
cd /etc/init.d/
echo $ROBOX_PASS | sudo -S chmod 775 boot_robox
echo $ROBOX_PASS | sudo -S chown root:root boot_robox
# enable this script to start at boot
echo $ROBOX_PASS | sudo -S update-rc.d boot_robox defaults
echo $ROBOX_PASS | sudo -S update-rc.d boot_robox enable

sync

# remove old scripts
if [ -s '/etc/systemd/system/start_robox.service' ]; then
  echo "Removing start_robox.service..."
  echo $ROBOX_PASS | sudo -S systemctl disable start_robox.service
  echo $ROBOX_PASS | sudo -S rm /etc/systemd/system/start_robox.service
fi

if [ -s '/etc/systemd/system/check_robox.service' ]; then
  echo "Removing check_robox.service..."
  echo $ROBOX_PASS | sudo -S systemctl disable check_robox.service
  echo $ROBOX_PASS | sudo -S rm /etc/systemd/system/check_robox.service
fi

if [ -s '/etc/init.d/start_robot' ]; then
  echo "Removing start_robot..."
  echo $ROBOX_PASS | sudo -S update-rc.d start_robot remove
  echo $ROBOX_PASS | sudo -S rm /etc/init.d/start_robot
fi

if [ -s '/etc/init.d/backup_boot' ]; then
  echo "Removing backup_boot..."
  echo $ROBOX_PASS | sudo -S update-rc.d backup_boot remove
  echo $ROBOX_PASS | sudo -S rm /etc/init.d/backup_boot
fi

if [ -s "${HOME_FOLDER}/.config/autostart/gnome-terminal.desktop" ]; then
  echo "Removing very old start script..."
  echo $ROBOX_PASS | sudo -S rm -fv ${HOME_FOLDER}/.config/autostart/gnome-terminal.desktop
fi

#install cartographer libs
bash ${TEMI_SETUP_FOLDER}/install_cartographer.bash

#copy depth ssd files
#bash ${TEMI_SETUP_FOLDER}/depth_track_files/depth_cpy_script.sh
if [ -s '/lib/libarmnn.so' ]; then
  echo $ROBOX_PASS | sudo -S rm -f /lib/libarmnn.so
  echo $ROBOX_PASS | sudo -S rm -f /lib/libarmnnTfLiteParser.so
fi

# syslogs
echo "Enable logs and config logrotate."
echo $ROBOX_PASS | sudo -S cp -fv ${TEMI_SETUP_FOLDER}/50-default.conf /etc/rsyslog.d/50-default.conf
echo $ROBOX_PASS | sudo -S systemctl enable rsyslog
echo $ROBOX_PASS | sudo -S mv /etc/cron.daily/logrotate /etc/cron.hourly/
echo $ROBOX_PASS | sudo -S sh -c " echo '/var/log/upstart/*.log {\nhourly\nmissingok\nrotate 0\ncompress\nnotifempty\nnocreate\n}' > /etc/logrotate.d/upstart "
echo $ROBOX_PASS | sudo -S sh -c " echo '~/.cache/upstart/*.log {\nhourly\nmissingok\nrotate 2\ncompress\nnotifempty\nnocreate\n}' > /etc/logrotate.d/cache_upstart "

sed -i 's/base_groundCam_y=.*/base_groundCam_y=-0.02f;/' ${ROBOT_CONFIG_DIR}/tfConfig.txt
sed -i 's/tilt_depth_cam_x=.*/tilt_depth_cam_x=0.1f;/' ${ROBOT_CONFIG_DIR}/tfConfig.txt
sed -i 's/tilt_depth_cam_y=.*/tilt_depth_cam_y=0.02f;/' ${ROBOT_CONFIG_DIR}/tfConfig.txt
sed -i 's/tilt_depth_cam_yaw=.*/tilt_depth_cam_yaw=0.0f;/' ${ROBOT_CONFIG_DIR}/tfConfig.txt
sed -i 's/tilt_depth_cam_pitch=.*/tilt_depth_cam_pitch=0.1f;/' ${ROBOT_CONFIG_DIR}/tfConfig.txt

echo "Detecting camera type..."
${TEMI_SETUP_FOLDER}/detect_camera_type | cat >${ROBOT_CONFIG_DIR}/camera_type.txt

python ${MODEL_ROBOT_CONFIG_DIR}/update_tf.py # old stuff for updating ground camera TF, history issues
