from PyQt5.QtGui import QIcon
from PyQt5.QtWidgets import QMenu, QAction
from utils import helpers, config
import os
import hashlib
import subprocess
from time import sleep
from utils.robox_helpers import RoboxHelpers

class FWsMenu(QMenu):
    def __init__(self, context):
        super(FWsMenu, self).__init__("&FWs", context)
        self._context_win = context
        self.roboxHelper = RoboxHelpers()
        self.show_up()

    def firmware_update(self, key):
        logs = ""
        logs += "\n ======\nStart Firmware Update for {}".format(key)
        self._context_win.update_section_logs_section(logs)
        if key!=config.BOTTOM_ST_VERSION:
            # init corresponding node
            if key == config.MB_VERSION:
                fw_file_key = "MB_"
            elif key == config.AUDIO_TILT_VERSION:
                fw_file_key = "Tilt_"
            elif key == config.HEAD_VERSION:
                fw_file_key = "Head_"
            elif key == config.BOTTOM_TOF_VERSION:
                fw_file_key = "Head_"
            elif key == config.BOTTOM_ST_VERSION:
                fw_file_key = "TOF_"
            else:
                print "firmware_update NOT SUPPORTED"
                return

            fw_file = None
            for file in os.listdir(config.LATEST_FIRMWARE_DIR):
                if file.startswith(fw_file_key):
                    fw_file = os.path.join(config.LATEST_FIRMWARE_DIR, file)
                    break
            if not fw_file or not os.path.isfile(fw_file):
                logs += "Can NOT find FW file for {} - {}".format(key, fw_file)
                print logs
                self._context_win.update_section_logs_section(logs)
                return

        # init corresponding node
        stop_node_command = ""
        start_new_node_name = ""
        fw_update_command = ""
        if key == config.MB_VERSION:
            stop_node_command = 'echo {}|sudo -S pkill -9 motherboard*'.format(config.SUDO_PASSWORD)
            start_new_node_name = 'motherboard'
            fw_update_command = "echo {}|sudo -S /home/ninetripod/workspace/Robox/ROS/temi_setup/HWBootloader.sh -b motherboard -u {}".format(
                config.SUDO_PASSWORD, fw_file)
        elif key == config.AUDIO_TILT_VERSION:
            stop_node_command = 'echo {}|sudo -S pkill -9 tilt*'.format(config.SUDO_PASSWORD)
            start_new_node_name = 'tilt'
            fw_update_command = "echo {}|sudo -S /home/ninetripod/workspace/Robox/ROS/temi_setup/HWBootloader.sh -b tilt -u {}".format(
                config.SUDO_PASSWORD, fw_file)
        elif key == config.HEAD_VERSION:
            stop_node_command = 'echo {}|sudo -S pkill -9 pbled*'.format(config.SUDO_PASSWORD)
            start_new_node_name = 'pbledmic'
            fw_update_command = "echo {}|sudo -S /home/ninetripod/workspace/Robox/ROS/temi_setup/HWBootloader.sh -b head -u {}".format(
                config.SUDO_PASSWORD, fw_file)
        elif key == config.BOTTOM_ST_VERSION:
            stop_node_command = 'echo {}|sudo -S pkill -9 tof_bottom*'.format(config.SUDO_PASSWORD)
            start_new_node_name = 'tof_bottom'

            # fw_update_command = "echo {}|sudo -S /home/ninetripod/workspace/Robox/ROS/ws/src/rqt_mmi/scripts/HWBootloader.sh -b tof -u {} -t {} -B {}".format(
            #     config.SUDO_PASSWORD, fw_file,config.BOTTOM_ST_APP_LATEST_FW_PATH,config.BOTTOM_ST_BOOT_LOADER_LATEST_FW_PATH)
            fw_update_command = "bash {}".format(config.UPDATE_BOTTOM_ST_SCRIPT_PATH)
        else:
            print "firmware_update NOT SUPPORTED"
            return

        if key!=config.BOTTOM_ST_VERSION:
            print "start update " + fw_file
            logs += "\n ======\nFW FILE:  " + fw_file
            self._context_win.update_section_logs_section(logs)
            # check the fucking md5sum
            hash_md5 = hashlib.md5()
            with open(fw_file, "rb") as f:
                for chunk in iter(lambda: f.read(4096), b""):
                    hash_md5.update(chunk)
            calculated_md5 = hash_md5.hexdigest()
            expected_md5 = fw_file.split('_')[-1].split('.')[0]
            if calculated_md5 == expected_md5:
                logs += "\n ======\n MD5 Check pass"
                self._context_win.update_section_logs_section(logs)
            else:
                logs += "\n ======\n File error: expected - {}; calculated - {}".format(expected_md5, calculated_md5)
                print logs
                self._context_win.update_section_logs_section(logs)
                return

        # stop the fucking nodes
        logs += "\n ======\nstop_node_command:  " + stop_node_command
        self._context_win.update_section_logs_section(logs)
        process = subprocess.Popen(stop_node_command, shell=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
        while True:
            output = process.stdout.readline()
            if output == '' and process.poll() is not None:
                break
            if output:
                print output.strip()
                logs += "\n" + output.strip()
                self._context_win.update_section_logs_section(logs)
        self._context_win.update_section_logs_section(logs)

        # start updating process
        logs += "\n ======\n fw_update_command:  " + fw_update_command
        logs += "\n ======\n updating..."
        self._context_win.update_section_logs_section(logs)
        process = subprocess.Popen(['xterm', '-e', fw_update_command], stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                                   stdin=subprocess.PIPE)
        logs += "\n fw update output: {}".format(process.wait())
        # print logs
        self._context_win.update_section_logs_section(logs)

        # start the node again
        logs += "\n ======\ Start Node Again:  " + start_new_node_name
        self._context_win.update_section_logs_section(logs)
        command = 'source ~/workspace/Robox/ROS/ws/devel/setup.bash; rosrun {} {}_node; sleep 3'.format(
            start_new_node_name, start_new_node_name)
        # print command
        process = subprocess.Popen(['xterm', '-e', command], stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                                   stdin=subprocess.PIPE)
       

    def motherboardCall(self):
        self.firmware_update(config.MB_VERSION)

    def headCall(self):
        self.firmware_update(config.HEAD_VERSION)

    def tiltCall(self):
        self.firmware_update(config.AUDIO_TILT_VERSION)

    def tabletCall(self):
        command = "rkflashtool v"
        process = subprocess.Popen(command, stdout=subprocess.PIPE, shell=True)
        output = process.communicate()[0]
        if not output:
            # install flash tool
            print "install rkflash tool"
            command = "echo 'Algo!@Robo#$01%10^18' | sudo -S dpkg -i /home/ninetripod/workspace/Robox/ROS/temi_setup/rkflashtool_arm64.deb"
            os.system(command)
        sleep(1)

        tablet_device_name=helpers.get_android_serial()
        if tablet_device_name:
            command = "adb -s " + tablet_device_name + " reboot bootloader"
            print command
            os.system(command)
            sleep(3)

            command = "echo 'Algo!@Robo#$01%10^18' | sudo -S chmod a=rwx -R /dev/bus/usb"
            os.system(command)
            sleep(0.2)

            command = "rkflashtool n"
            os.system(command)
            sleep(0.2)

            command = "rkflashtool w system < " + os.path.join(config.LATEST_FIRMWARE_DIR, "ls/system.img")
            os.system(command)
            sleep(0.2)
            
            command = "rkflashtool w misc < " + os.path.join(config.LATEST_FIRMWARE_DIR, "ls/misc.img")
            os.system(command)
            sleep(0.2)


            command = "rkflashtool w kernel < " + os.path.join(config.LATEST_FIRMWARE_DIR, "ls/kernel.img")
            os.system(command)
            sleep(0.2)


            command = "rkflashtool w recovery < " + os.path.join(config.LATEST_FIRMWARE_DIR, "ls/recovery.img")
            os.system(command)
            sleep(0.2)

            command = "rkflashtool w boot < " + os.path.join(config.LATEST_FIRMWARE_DIR, "ls/boot.img")
            os.system(command)
            sleep(0.2)

            command = "rkflashtool w resource < " + os.path.join(config.LATEST_FIRMWARE_DIR, "ls/resource.img")
            os.system(command)
            sleep(0.2)

            
            command = "rkflashtool b"
            os.system(command)
            sleep(1)

            self._context_win.mATPConnections.start()
            pass
        else:
            print "failed"

    def groundCamCall(self):
        self.roboxHelper.kill_robot_nodes(config.GROUND_CAMERA_NODE_NAME)
        self.roboxHelper.kill_inmotion_sdk_progresses()
        #command = "rm -rf {};{} {}".format(config.GROUND_CAMERA_VERSION_FILE_PATH,config.UPGRADE_GROUND_CAM_FILE_PATH,config.GROUND_CAMERA_LATEST_FW_PATH)
        command = "bash {}".format(config.UPDATE_GROUND_ORBBEC_CAMERA_FW_SCRIPT_PATH)
        terminal = ['xterm', '-e', command]
        subprocess.Popen(terminal, stdout=subprocess.PIPE, stderr=subprocess.PIPE, stdin=subprocess.PIPE) 

    def bottomSTCall(self):
        self.firmware_update(config.BOTTOM_ST_VERSION)


    def show_up(self):
        # Create new action
        headAction = QAction('&Head FW Upgrade', self)
        headAction.triggered.connect(self.headCall)

        # Create new action
        mbAction = QAction('&Motherboard FW Upgrade', self)
        mbAction.triggered.connect(self.motherboardCall)

        # Create exit action
        tiltAction = QAction('&Tilt FW Upgrade', self)
        tiltAction.triggered.connect(self.tiltCall)

        # Create exit action
        tabletAction = QAction('&Tablet FW Upgrade', self)
        tabletAction.triggered.connect(self.tabletCall)

        # Create ground camera tof action
        groundCamAction = QAction('&Ground camera FW Upgrade', self)
        groundCamAction.triggered.connect(self.groundCamCall)

        #bottomst action
        bottomSTAction = QAction('&Bottom ST FW Upgrade', self)
        bottomSTAction.triggered.connect(self.bottomSTCall)



        self.addAction(headAction)
        self.addAction(mbAction)
        self.addAction(tiltAction)
        self.addAction(tabletAction)
        self.addAction(groundCamAction)
        self.addAction(bottomSTAction)

