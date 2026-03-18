#!/bin/bash

HOME_FOLDER="${HOME}"
ROBOX_PATH="${HOME_FOLDER}/workspace/Robox/ROS/ws"
ROBOT_CONFIG_DIR="${HOME_FOLDER}/robot_config"
DEVEL_FOLDER="${ROBOX_PATH}/devel"
RES_FOLDER="${ROBOX_PATH}/res"
TEMI_SETUP_FOLDER="${ROBOX_PATH}/../temi_setup"

SCRIPT_DIR=$( cd -- "$( dirname -- "${BASH_SOURCE[0]}" )" &> /dev/null && pwd )

source ${DEVEL_FOLDER}/setup.bash
cd ${ROBOX_PATH}

echo "Clear Hashes!"
rm -rf ${HOME_FOLDER}/hashes

if [ -s "${ROBOT_CONFIG_DIR}/robox_nodes_config.yaml" ]; then
  echo "${ROBOT_CONFIG_DIR}/robox_nodes_config.yaml exist, we are good."
else
  echo "Enter robox boot fix, as ${ROBOT_CONFIG_DIR}/robox_nodes_config.yaml does not exist."
  bash ${TEMI_SETUP_FOLDER}/robox_boot_fix.bash
  if [ -s "${ROBOT_CONFIG_DIR}/robox_nodes_config.yaml" ]; then
    echo "${ROBOT_CONFIG_DIR}/robox_nodes_config.yaml exist after fix, try start nodes now.."
  fi
fi
# start the nodes
python ${SCRIPT_DIR}/launch_robox_nodes_from_yaml.py ${ROBOT_CONFIG_DIR}/robox_nodes_config.yaml