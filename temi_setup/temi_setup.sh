#!/bin/sh
ROBOX_PASS='Algo!@Robo#$01%10^18'

HOME_FOLDER="${HOME}"

SCRIPT_DIR=$(cd -- "$(dirname -- '${BASH_SOURCE[0]}')" &>/dev/null && pwd)
echo "====== ${SCRIPT_DIR}"
cd ${SCRIPT_DIR}
sh ${SCRIPT_DIR}/stop_robot.sh
echo "====== Clean up workspace"
# Clear workspace
rm -rfv ${HOME_FOLDER}/Desktop/deploy_framework.sh
rm -rfv ${HOME_FOLDER}/Desktop/clone_test_program.sh
rm -rfv ${HOME_FOLDER}/Desktop/rqt_mmi.desktop
rm -rfv ${HOME_FOLDER}/automation
rm -rfv ${HOME_FOLDER}/bagFiles

rm -rfv ${HOME_FOLDER}/Maps
rm -rfv ${HOME_FOLDER}/Heights_Maps
rm -rfv ${HOME_FOLDER}/heights_mapping_hash
rm -rfv ${HOME_FOLDER}/pp_hash_maps
rm -rfv ${HOME_FOLDER}/local_obs_hash_depth
rm -rfv ${HOME_FOLDER}/local_obs_hash
rm -rfv ${HOME_FOLDER}/logs
rm -rfv ${HOME_FOLDER}/.ros
rm -rfv ${HOME_FOLDER}/workspace/Robox/ROS/mb_fw
rm -rfv ${HOME_FOLDER}/workspace/Robox/ROS/tilt_fw
rm -rfv ${HOME_FOLDER}/workspace/Robox/ROS/pbled_fw
rm -rfv ${HOME_FOLDER}/reset_inmotion_camera.py
rm -rfv ${HOME_FOLDER}/ws_backup_OTA.tar.gz
rm -rfv ${HOME_FOLDER}/started_ota_process
rm -rfv ${HOME_FOLDER}/updates_done
rm -rfv ${HOME_FOLDER}/x3399_install_all.sh
rm -rfv ${HOME_FOLDER}/x3399_update_config.sh
rm -rfv ${HOME_FOLDER}/Desktop/good
rm -rfv ${HOME_FOLDER}/Desktop/BackuoFolder_OK.txt
rm -rfv ${HOME_FOLDER}/Desktop/Robox_OK.txt
echo $ROBOX_PASS | sudo -S rm -rfv ${HOME_FOLDER}/ws_old_OTA
echo $ROBOX_PASS | sudo -S rm -rfv ${HOME_FOLDER}/safe_old_backup
echo $ROBOX_PASS | sudo -S rm -rfv ${HOME_FOLDER}/robox_backup
echo $ROBOX_PASS | sudo -S rm -rfv /var/log/

echo "====== Setup autostart boot"
rm -fv ${HOME_FOLDER}/robot_config/*.yaml
bash ${SCRIPT_DIR}/robox_boot_fix.bash
