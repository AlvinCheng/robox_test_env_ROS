#!/bin/bash

#Version=2.0
#1.8 - added upstart log delete routine
#2.0 - enable login screen and fix bootup

ROBOX_PASS='Algo!@Robo#$01%10^18'
echo "ENVs: "
env
echo "Current running as ${USER}"

HOME_FOLDER="${HOME}"
ROBOX_PATH="${HOME_FOLDER}/workspace/Robox/ROS/ws"
ROBOT_CONFIG_DIR="${HOME_FOLDER}/robot_config"
DEVEL_FOLDER="${ROBOX_PATH}/devel"
RES_FOLDER="${ROBOX_PATH}/res"
TEMI_SETUP_FOLDER="${ROBOX_PATH}/../temi_setup"
STARTUP_SCRIPTS_PATH="${HOME_FOLDER}/startup_scripts/"

CAMERA_TYPE_FILE_PATH="${ROBOT_CONFIG_DIR}/camera_type.txt"

#double check whether we need to detect camera type here
echo "==============CAMERA TYPE DETECT============="
if grep -q "INMOTION_CAMERA" "$CAMERA_TYPE_FILE_PATH"; then
    echo "suspec there something wrong,try to fix it again"
    ${TEMI_SETUP_FOLDER}/detect_camera_type | cat >${ROBOT_CONFIG_DIR}/camera_type.txt
fi

echo "==============Starting ROBOX Nodes.============="
echo
bash ${TEMI_SETUP_FOLDER}/full_som_launch.sh

echo "==============SMP Affinitiy Assignment.============="
echo 
bash ${STARTUP_SCRIPTS_PATH}/smp_affinity_assign.sh

echo "==============Clean Ups============="
echo 
# Remove everything except for devel and res from workspace (for now, ignore scripts and launchers as well)
#find ${ROBOX_PATH} -mindepth 1 -maxdepth 1 -type d -not \( \( -name 'devel' \) -or \( -name 'res' \) -or \( -name 'scripts' \) -or \( -name 'launchers' \) -or \( -name 'new_updates' \) \) -exec rm -rf {} +
#rm ${ROBOX_PATH}/*

#remove var logs folder if too big
if [ -s '/var/logs' ]; then
  SIZE_LIMIT_UPSTART=500
  DIRSIZE=$(du -sm /var/logs | awk '{print $1}')
  if [ "$DIRSIZE" -gt "$SIZE_LIMIT_UPSTART" ]; then
    echo "/var/logs size is - $DIRSIZE , deleting /var/logs folder"
    rm -rf /var/logs
    sync
  fi
fi
#remove upstart logs folder if too big
if [ -s "${HOME_FOLDER}/.cache/upstart" ]; then
  SIZE_LIMIT_UPSTART=500
  DIRSIZE=$(du -sm ${HOME_FOLDER}/.cache/upstart | awk '{print $1}')
  if [ "$DIRSIZE" -gt "$SIZE_LIMIT_UPSTART" ]; then
    echo "upstart size is - $DIRSIZE , deleting upstart folder"
    rm -rf ${HOME_FOLDER}/.cache/upstart
    sync
  fi
fi
#remove robox logs folder if too big
if [ -s '${HOME_FOLDER}/logs' ]; then
  SOMELIMIT=2048
  DIRSIZE=$(du -sm ${HOME_FOLDER}/logs | awk '{print $1}')
  if [ "$DIRSIZE" -gt "$SOMELIMIT" ]; then
    echo "logs size is - $DIRSIZE , deleting logs folder"
    rm -rf ${HOME_FOLDER}/logs
    sync
  fi
fi

if [ -s '/etc/init.d/boot_robox' ]; then
  echo "boot_robox exist, we are good."
else
  echo "Enter robox boot fix, as boot_robox does not exist."
  bash ${TEMI_SETUP_FOLDER}/robox_boot_fix.bash
  if [ -s '/etc/init.d/boot_robox' ]; then
    echo "boot_robox exist after fix, reboot now.."
    reboot
  fi
fi

# Run check_revert_version script - revert version if nodes won't work properly
echo "==============Check Revert Version============="
echo 
bash ${HOME_FOLDER}/startup_scripts/check_revert_version.bash
if [ $? -eq 0 ]; then
  touch ${HOME_FOLDER}/Desktop/Robox_OK.txt
  echo "Everyhing is ok ! bye bye"
  echo $ROBOX_PASS | sudo -S systemctl stop sshd.service
  echo $ROBOX_PASS | sudo -S systemctl disable NetworkManager.service
 # echo $ROBOX_PASS | sudo -S init 3 # default close gui, NOTICE: this can not be run as system service otherwise it will be stucked here.
  # HDMI_STATUS_PATH='/sys/devices/platform/display-subsystem/drm/card0/card0-HDMI-A-1/status'
  # [ `cat ${HDMI_STATUS_PATH}` != "off" ] && echo $ROBOX_PASS | sudo -S bash -c "echo off > ${HDMI_STATUS_PATH}; service lightdm restart"
else
  # Restart robox
  sleep 15
  echo "Reverted Version! Rebooting..."
  reboot
fi
