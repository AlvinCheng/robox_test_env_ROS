#!/usr/bin/env python

import os
import sys
from time import sleep

from PyQt5.QtWidgets import QApplication

from ui.main_ui import MainWin
from utils import config, helpers
import subprocess
from utils.robox_helpers import RoboxHelpers

def prepare_test_env():
    # test modes
    # stop robot kill in another thread
    command = "bash %s" % config.STOP_ROBOT_SCRIPT_PATH
    os.system(command)

    print("+++++test mode: ", config.TEST_MODE)
    if config.TEST_MODE == config.TEST_MODE_REPAIR or config.TEST_MODE==config.TEST_MODE_TOP_GROUND_TF_CALIBRATION:
        print("start deploy test env-----------------------3")
        # repair mode or calibration mode, not much to prepare
        os.system("rsync -avPz " + os.path.join(config.ROOT_DIR, "resource/test_env/devel_lib/") + " /home/ninetripod/workspace/Robox/ROS/ws/devel/lib/")
        os.system("rsync -avPz " + os.path.join(config.ROOT_DIR, "resource/test_env/res_generic_lib/") + " /home/ninetripod/workspace/Robox/ROS/ws/res/generic_lib")
        #rename health_monitor dir
        os.system("mv /home/ninetripod/workspace/Robox/ROS/ws/devel/lib/health_monitor /home/ninetripod/workspace/Robox/ROS/ws/devel/lib/health_monitor_bk")
    #  factory 
    #elif config.TEST_MODE == config.TEST_MODE_DEBUG or config.TEST_MODE == config.TEST_MODE_MB or config.TEST_MODE_HEAD:
    elif config.TEST_MODE in [config.TEST_MODE_DEBUG, config.TEST_MODE_MB, config.TEST_MODE_HEAD]:
        print("start deploy test env-----------------------2")
        pass
    else:

        print("start deploy test env-----------------------1")
        # not repair mode
        #deploy test env
        if config.TEST_MODE == config.TEST_MODE_UDISK_OFFLINE:
            os.system("bash /home/ninetripod/workspace/Robox/ROS/ws/src/rqt_mmi/scripts/deploy_test_env.sh udisk_offline")
        else:
            print("start deploy test env-----------------------")
            os.system("bash /home/ninetripod/workspace/Robox/ROS/ws/src/rqt_mmi/scripts/deploy_test_env.sh factory")

        # update zmq here
        if "update_python_zmq" not in helpers.get_answer_from_cmd("ps -A"):
            try:
                import zmq
                if zmq.pyzmq_version().startswith("15"):
                    helpers.run_script_with_sudo(os.path.join(config.ROOT_DIR, 'scripts/install_zeromq.sh; sleep 3'))
            except Exception:
                os.system("echo {}| sudo -S apt install python-zmq -y")
        
        #run another script
        helpers.run_script_with_sudo(os.path.join(config.ROOT_DIR, 'scripts/remove_irq.bash; sleep 3'))



        #install cartographer libs
        command = "bash /home/ninetripod/workspace/Robox/ROS/temi_setup/install_cartographer.bash"
        os.system(command)
        #copy depth ssd files
        command = "bash /home/ninetripod/workspace/Robox/ROS/temi_setup/depth_track_files/depth_cpy_script.sh"
        os.system(command)

        #copy orbbec rules files
        #command = "echo {} | sudo cp -rf {} /etc/udev/rules.d/".format(config.SUDO_PASSWORD,os.path.join(config.ROOT_DIR, 'resources', '56-orbbec-usb.rules'))
        os.system(command)
        #restart udev service
        command = "echo {} | sudo udevadm control --reload && sudo udevadm trigger".format(config.SUDO_PASSWORD)
        os.system(command)
        # Remove folders before starting nodes please
        try:
            #os.system("echo {}| sudo mount -a".format(config.SUDO_PASSWORD))
            os.system("rsync /home/ninetripod/workspace/Robox/ROS/temi_setup/.bashrc /home/ninetripod/")
            os.system("rm -rfv /home/{}/logs".format(config.USERNAME))
            os.system("rm -rfv /home/{}/Maps".format(config.USERNAME))
            os.system("rm -rfv /home/{}/Heights_Maps".format(config.USERNAME))
            os.system("rm -rfv /home/{}/heights_mapping_hash".format(config.USERNAME))
            os.system("rm -rfv /home/{}/pp_hash_maps".format(config.USERNAME))
            os.system("rm -rfv /home/{}/local_obs_hash".format(config.USERNAME))
            os.system("echo {}| sudo -S rm -rfv /home/{}/robox_backup".format(config.SUDO_PASSWORD, config.USERNAME))
            os.system("echo {}| sudo -S rm -rfv /home/{}/ws_backup_OTA.tar.gz".format(config.SUDO_PASSWORD, config.USERNAME))
            os.system("echo {}| sudo -S rm -rfv /home/{}/ws_old_OTA".format(config.SUDO_PASSWORD, config.USERNAME))
            os.system("echo {}| sudo -S rm -rfv /home/{}/robox_backup*".format(config.SUDO_PASSWORD, config.USERNAME))
            os.system("rm -rfv /home/{}/automation".format(config.USERNAME))
            os.system("rm -rfv /home/{}/bagFiles".format(config.USERNAME))
            os.system("rm -rfv /home/{}/head_version".format(config.USERNAME))
            os.system("rm -rfv /home/{}/ground_version".format(config.USERNAME))
            os.system("rm -rfv /home/{}/robot_config/lidar_calibration_polynomial_fit_result.txt".format(config.USERNAME))
        except OSError as e:  ## if failed, report it back to the user ##
            print ("Error: %s - %s." % (e.filename, e.strerror))


    process = helpers.run_script(os.path.join(config.ROOT_DIR, 'scripts', 'start_common_nodes.sh'))
    # if config.U_disk_floder:
    #     latest_robox_folder = config.U_disk_floder + "/latest_robox/robox_framework/latest"
    # else:
    #     latest_robox_folder = config.LATEST_ROBOX_DIR_UDISK_OFFLINE
    # print("================ {} {}".format(config.U_disk_floder,latest_robox_folder))
    # print("================ {}".format(config.TEST_MODE))
    latest_robox_folder =config.LATEST_ROBOX_DIR_FACTORY
    if config.TEST_MODE == config.TEST_MODE_REPAIR or config.TEST_MODE == config.TEST_MODE_TOP_GROUND_TF_CALIBRATION:
        latest_robox_folder = config.LATEST_ROBOX_DIR_REPAIR
    elif config.TEST_MODE == config.TEST_MODE_UDISK_OFFLINE:
        latest_robox_folder = config.LATEST_ROBOX_DIR_UDISK_OFFLINE
    elif config.TEST_MODE == config.TEST_MODE_MB:
        return
    # start another process here downloading the robox from server
    if config.TEST_MODE  == config.TEST_MODE_FACTORY:
        process = helpers.run_script(os.path.join(config.ROOT_DIR, 'scripts', 'download_latest_robox.sh') + " " + latest_robox_folder)