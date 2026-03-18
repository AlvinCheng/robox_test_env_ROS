#!/usr/bin/env python
# encoding: utf-8

import hashlib

from generic_lib.msg import headStatus
from generic_lib.msg import mbAdvanceStatus
from generic_lib.msg import tiltAdvanceStatus
from base.section_base import SectionBase
from utils import helpers
from utils import config
from utils.zmq_subscriber import zmqSubscriber
from generic_lib.msg import nodeCommand, std_msgs, mbAdvanceStatus
from time import sleep
from python_qt_binding.QtCore import Signal
import subprocess
import os
from generic_lib.msg import STRangeARR_MultiZone
from utils.inmotion_tool import *


class ATPConnections(SectionBase):
    MAX_LOOP_COUNT = 20
    update_mb_head_version_ui_signal = Signal(str,str,dict)  # test item name, statusStr Passed failed
    TABLET_LINE_STR = "2207:0011"

    TABLET_USB_CONNECTION = "TABLET USB"
    TABLET_ADB_CONNECTION = "TABLET ADB"
    
    motherbd_version = ""
    tilt_version = ""
    head_version = ""
    lidar_version = "R14"
    hcam_version = ""
    gcam_version = ""
    robox_version = "NOT_EXIST"
    tablet_adb = False
    HEAD_GROUND_ORBBEC_TOF_EXPECT_VERSION = "RD1001"
    HEAD_GROUND_ORBBEC_TOF_EXPECT_OLD_VERSION = "RD2434"
    TABLET_TVA1325G_EXPECT_VERSION_EN = "20221102"
    TABLET_TVA1325G_EXPECT_VERSION_CN = "20220907"

    image_version = ""
    bottom_st_version = ""
    bottom_st_bootloader_version = ""
    app_luckstartautoinstall_ver = ""

    CATEGORY_TABLET_APP_VERTION = [config.LUCKY_STAR_TABLET_VER,
                                   config.TEMI_LAUNCHER_VERSION,
                                   config.APP_CAMERA_VER,
                                   config.APP_FIND_VER,
                                   config.APP_IHEARTRADIO_VER,
                                   config.APP_KNOWLEDGE_VER,
                                   config.APP_NEWS_VER,
                                   config.APP_LOCALMEDIA_VER,
                                   config.APP_WEATHER_VER,
                                   #config.APP_YOUTUBE_VER,             
                                   config.ANDROID_TOOLS_PACKAGE_NAME,
                                   #config.APP_FIREDOME_VER_EN,
                                   config.APP_BROWER_EN,
                                   config.APP_TEMI_FACE_EN,
                                   #config.APP_GBOARD_INPUTMETHOD,
                                   config.APP_YOUTUBE_VER_NEW,
                                   config.APP_LAUNCHER_CAPTIVEPORTAL_VER
                                   ]

    CATEGORY_TABLET_APP_VERTION_CN = [
                                   config.LUCKY_STAR_TABLET_VER,
                                   config.TEMI_LAUNCHER_VERSION_CN,
                                   config.APP_CAMERA_VER_CN,
                                   config.APP_BTOB_VER_CN,
                                   config.APP_AUDIO_VER_CN,
                                   config.APP_CHAT_VER_CN,
                                   config.APP_GRAPHIC_VER_CN,
                                   config.APP_KNOWLEDGE_VER_CN,
                                   config.APP_MUSIC_VER_CN,
                                   config.APP_SMARTHOUSE_VER_CN,
                                   config.APP_WEATHER_VER_CN,
                                   config.APP_POETRY_VER_CN,
                                   config.APP_VEDEO_DEMO_VER_CN,
                                   config.APP_NEWS_VER_CN,
                                   config.ANDROID_TOOLS_PACKAGE_NAME,
                                   config.APP_IO_FIREDOME_CN,
                                   config.APP_TEMI_FACE_CN,
                                   config.APP_BROWER_CN,
                                   config.APP_GBOARD_INPUTMETHOD
                                   ]

    CATEGORY_FIRMWARE_VERTION = ["mb_version",
                                 "audio_tilt_version",
                                 "head_version",
                                 "lidar_version",
                                 "head_tof_version",
                                 "bottom_tof_version",
                                 "bottom_st_version",
                                 "bottom_st_bootloader_version"]
    CATEGORY_ROBOX_VERTION = ["robox_version"]
    CATEGORY_IMAGE_VERTION = ["image_ver"]

    # GROUND_TOF_PATH = "/dev/groundcam"
    # HEAD_TOF_PATH = "/dev/headcam_depth"
    # HEAD_RGB_PATH = "/dev/headcam_rgb"
    # MOTHER_BOARD_PATH = "/dev/S4"
    # PBLED_PATH = "/dev/PBled"
    # TILT_PATH = "/dev/ttyS1"
    # TABLET_PATH = "/dev/Y10"
    PATH_TEST_DICT = {
        "/dev/groundcam": False,
        "/dev/headcam_depth": False,
        "/dev/headcam_rgb": False,
        # motherboard
        "/dev/ttyS4": False,
        "/dev/PBled": False,
        # tilt and audio
        "/dev/ttyS1": False,
        # ydlidar
        "/dev/ttyS0": False,
        # bottom st tof
        "/dev/ttyS3": False,
        # "/dev/Y10": False
    }

    def __init__(self):

        super(ATPConnections, self).__init__(config.ATP_CONNECTIONS_TEST)
        self.roboxHelper.pub_sys_command(config.SYSCOMMAND_DISABLE_LPM_MODE_COMMAND)
        self.roboxHelper.pub_sys_command(config.SYSCOMMAND_ENABLE_MOTHERBOARD_DEBUG)


        #snowboy tuning for mic test
        if not config.MIC_TEST_MODE_DINGDANG:
            self.roboxHelper.pub_sys_command(config.SYSCOMMAND_SNOWBOY_TUNING_COMMAND,config.SYSCOMMAND_SNOWBOY_TUNING_SUBCOMMAND)
        
        # if config.TEST_MODE != config.TEST_MODE_HEAD:
        #     if not self.roboxHelper.set_lidar_rpm(config.LIDAR_SPEED_RPM_690_PERCENT,config.LIDAR_RPM_690):
        #         raise Exception("lidar rpm seting failed")

        #comment the following code block, check the lidar speed in the later spetic related item
        # if config.TEST_MODE != config.TEST_MODE_HEAD:
        #     if not self.roboxHelper.check_lidar_speed():
        #         raise Exception("lidar rpm seting failed")

        if config.TEST_MODE == config.TEST_MODE_OFFICE or config.TEST_MODE_FORCE \
            or config.TEST_MODE == config.TEST_MODE_DEBUG:
            self.MAX_LOOP_COUNT = 5
        if config.TEST_MODE==config.TEST_MODE_REPAIR or config.TEST_MODE==config.TEST_MODE_TOP_GROUND_TF_CALIBRATION:
            self.MAX_LOOP_COUNT = 80
        

    def resetParams(self):
        self.section_status = config.SECTION_TESTING
        self.PATH_TEST_DICT = {key: False for key in self.PATH_TEST_DICT}
        self.firmvare_version_dic = {}
        self.robox_version_dic = {}
        self.tablet_app_version_dic = {}
        self.image_version_dic = {}
        self.other_fields_dit= {}
        self.firmware_version_isok = True
        self.flag_catagery = True
        self.tablet_lsusb = False
        self.tablet_adb = False
        self.result = ""
        self.tablet_device_name=""
        self.image_version = ""
        self.loop_count = 0
        self.bluetoolth_address_ok=False
        self.robox_version=""
        self.board_version=None  #1 new mb 0:old mb
        self.is_ground_inmotion_tof = True
        self.is_head_inmotion_tof = True
        self.module_config_is_correct = True
        
        self.top_power_12v =False
        self.wireless_chager =False
        self.cliff_test = False
        self.head_method_sunny_rgb = False
        self.is_head_orbbec_tof = False
        self.is_ground_orbbec_tof = False

        if self.roboxHelper.getGroundTOFCameraType() == config.GROUND_ORBBEC_TOF_CAMERA_TYPE:
            self.is_ground_inmotion_tof = False
        if self.roboxHelper.getHeadTOFCameraType() == config.HEAD_ORBBEC_TOF_CAMERA_TYPE:
            self.is_head_inmotion_tof = False
        self.tablet_model_info = ""
        self.model_name = config.MODULE_NAME_DVT5

    def bottom_st_Sensor_callback(self,msg):
        self.bottom_st_version=msg.version
        if self.bottom_st_version and 'nknow' not in self.bottom_st_version:
            print "we got something about bottom_st_version\n"
            self.tof_bottom_sub.unregister()
            self.bottom_st_version = self.bottom_st_version.strip().split(" ")[0]
            self.bottom_st_bootloader_version = msg.version.strip().split(" ")[6]
        #print "bottom_st_version:{}---bottom_st_bootloader_version:{}".format(self.bottom_st_version,self.bottom_st_bootloader_version)


    def motherbd_version_callback(self, msg):
        self.motherbd_version = msg.fw_version[0:len(msg.fw_version) - 1]
        # check version and filtering out the first 'unknown' strings
        if self.motherbd_version and 'nknow' not in self.motherbd_version:
            print "we got something about motherboard_ver\n"
            self.mdb_sub.unregister()
            self.motherbd_version = self.motherbd_version.strip().split(" ")[0]
        print "motherboard_ver:{}\n".format(self.motherbd_version)

    def tilt_version_callback(self, msg):
        self.tilt_version = msg.FwVersion[0:len(msg.FwVersion) - 1]
        # check version and filtering out the first 'unknown' strings
        if self.tilt_version and 'nknow' not in self.tilt_version:
            print "we got something about tilt_version\n"
            self.tilt_sub.unregister()
            self.tilt_version = self.tilt_version.strip().split(" ")[0]
        print "tilt_version:{}\n".format(self.tilt_version)

    def head_version_callback(self, msg):
        self.head_version = msg.fw_version[0:len(msg.fw_version) - 1].strip().split(" ")[0]
        if self.head_version and 'nknow' not in self.head_version:
            print "we got something about head_version\n"
            self.head_sub.unregister()
            self.head_version = self.head_version.strip().split(" ")[0]
        print "head_version:{}\n".format(self.head_version)

    def lidar_version_callback(self, msg):
        self.lidar_version = msg.fw_version[0:len(msg.fw_version)]
        if self.lidar_version:
            print "we got something about lidar_version\n"
            self.lidar_sub.unregister()
            self.lidar_version = self.lidar_version.strip().split(" ")[0]
        self.lidar_version = "R14"
        print "lidar_version:{}\n".format(self.lidar_version)

    def get_gcam_version(self):
        self.roboxHelper.pub_sys_command("GROUND_GET_VERSION")

    def syscommand_callback(self,msg):
        if msg.command =="GROUND_SEND_VERSION" and 'nknow' not in self.gcam_version:
            self.gcam_version=msg.subCommand
            print "gcam_version:{}".format(self.gcam_version)
        elif msg.command =="HEAD_CAMERA_SEND_VERSION" and 'nknow' not in self.hcam_version:
            self.hcam_version = msg.subCommand
            print "hcam_version:{}".format(self.hcam_version)
        elif msg.command ==config.CLIFF_SEND_CMD:
            print"command:{} command:{}".format(msg.command,msg.subCommand)
            cliff_info=msg.subCommand
            print "cliff_info:{}".format(cliff_info)
            print("cliff_info split:{}".format(cliff_info.split("\n")))
            self.board_version=cliff_info.split("\n")[1].split(":")[1]
            #self.is_flash_saved=cliff_info.split("\n")[0].split(":")[1]
            #print "board_version:{} is_flash_saved:{}".format(self.board_version,self.is_flash_saved)
            print "board_version:{}".format(self.board_version)
        if self.gcam_version and self.hcam_version and self.board_version!=None:
            self.syscommand_sub.unregister()
    def get_orbbec_hcam_version(self):
        self.roboxHelper.stop_head_tof_nodes()
        orbbec_head_get_version_cmd = '{} {} {}'.format(config.SDK_ORBBEC_NES_CAM_FILE_PATH, 'h', 'v')
        output = subprocess.Popen(orbbec_head_get_version_cmd, shell=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
        lines_iterator = iter(output.stdout.readline, "")
        for line in lines_iterator:
            nline = line.rstrip()
            result = "Camera fireware version" in nline
            if result:
                print("=====nline============:{}".format(nline))
                item = nline.split("version:")
                self.hcam_version = item[1].strip().split(" ")[0]
                return    
        
    def get_inmotion_hcam_version(self):
        output = run_inmotion_tool(INMOTION_CAMERA_ID_HEAD, INMOTION_CAMERA_FUNCTION_STATUS)
        lines_iterator = iter(output.stdout.readline, "")
        for line in lines_iterator:
            nline = line.rstrip()
            result = "Mcu Firmware Version" in nline
            if result:
                item = nline.split(":")
                self.hcam_version = item[1].strip().split(" ")[0]
                return
        print "head_tof_version:{}".format(self.hcam_version)

    def check_robox_version(self):
        self.robox_version = "NOT_EXIST"
        if config.U_disk_floder:
            latest_robox_folder = config.U_disk_floder + "/latest_robox/robox_framework/latest"
        else:
            latest_robox_folder = config.LATEST_ROBOX_DIR_FACTORY
        #latest_robox_folder = config.LATEST_ROBOX_DIR_FACTORY
        if config.TEST_MODE == config.TEST_MODE_REPAIR or config.TEST_MODE == config.TEST_MODE_TOP_GROUND_TF_CALIBRATION:
            latest_robox_folder = config.LATEST_ROBOX_DIR_REPAIR

        if os.path.isdir(latest_robox_folder):
            # exist
            for filename in os.listdir(latest_robox_folder):
                if filename.endswith("robox.tar.gz"):
                    # deal with filename
                    self.robox_version = ('_').join(filename.split('_')[1:-1])

        if self.robox_version and 'nknow' not in self.robox_version:
            self.globalState.firmware_versions_dict[config.ROBOX_VERSION] = self.robox_version

        self.flag_catagery = True
        for key in self.robox_version_dic:
            if key not in self.globalState.firmware_versions_dict:
                self.globalState.firmware_versions_dict[key] = 'unknown'
            #for debug info
            print "expected robox_version:{} actual robox_version:{}".format(self.robox_version_dic[key],self.globalState.firmware_versions_dict[key])
            if self.robox_version_dic[key] != self.globalState.firmware_versions_dict[key]:
                if self.flag_catagery:
                    self.result += "======Robox Version（机器人Robox版本）=======\n"
                    self.flag_catagery = False
                self.result += "{} - Expected({}); OnBoard({})\n".format(key, self.robox_version_dic[key],
                                                                        self.globalState.firmware_versions_dict[key])
                self.firmware_version_isok = False
        #self.result += "\n"

    def check_image_version(self):
        filePath = config.IMAGE_VERSION_FILE_PATH
        if not os.path.exists(filePath):
            return None
        file_ob = open(filePath, 'r+')

        image_version = file_ob.readline()
        self.image_version = image_version.strip('\n').split('=')[1]
        
        self.globalState.firmware_versions_dict[config.IMAGE_VERSION] = self.image_version

        self.flag_catagery = True
        for key in self.image_version_dic:
            if key not in self.globalState.firmware_versions_dict:
                self.globalState.firmware_versions_dict[key] = 'unknown'
            print "expected image_version:{} actual image_version:{}".format(self.image_version_dic[key],self.globalState.firmware_versions_dict[key])
            if self.image_version_dic[key].strip() != self.globalState.firmware_versions_dict[key].strip():
                if self.flag_catagery:
                    self.flag_catagery = False
                    self.result += "====Linux Image Version（Linux系统镜像版本）======\n"
                self.result += "{} - Expected({}); OnBoard({})".format(key, self.image_version_dic[key],
                                                                        self.globalState.firmware_versions_dict[key])
                self.firmware_version_isok = False

                print "expected board_version:(0||1) actual board_version:{}".format(self.board_version)
                # if self.board_version==config.OLD_MB_VERSION:
                os.system("bash {}".format(os.path.join(config.ROOT_DIR, 'scripts', 'x3399_linux_ota.bash')))
        self.result += "\n"

    def get_robot_name(self):
        name_file = open(config.ROBOT_NAME_FILE_PATH, "r+")
        for line in name_file.readlines():
            return line.strip('\n')

    def set_robot_name(self, name):
        name_file = open(config.ROBOT_NAME_FILE_PATH, "w+")
        name_file.write("{}\n".format(name))

    def are_all_tests_ok(self):
        result=False
        result = (False not in self.PATH_TEST_DICT.values()) and self.tablet_adb and self.tablet_lsusb and self.firmware_version_isok and self.module_config_is_correct
        return result


    def check_all_versions_loop(self):
        while (self.loop_count < self.MAX_LOOP_COUNT and not self.are_all_tests_ok()):
            print "\n\n=============== check_all_versions_loop =============== {} \n".format(self.loop_count)
            #defualt value
            self.firmware_version_isok =True
            self.result = ""
            #check tablet usb and adb first
            if self.tablet_lsusb and self.tablet_adb:
                self.check_tablet_firmware_apps_version()
            else:
                self.check_tablet_device()
                self.firmware_version_isok=False
                if not self.tablet_lsusb:
                    print "the tablet usb device number is wrong,expected 2207:0011"
                if not self.tablet_adb:
                    print "No tablet device found!"
            #check other version
            self.check_devices()
            self.check_robox_version()
            self.check_image_version()  
            self.checkfirmwareVersions()
            self.check_memory_size()
            self.check_motherboard_GPU()

            self.section_status = config.SECTION_TESTING
            # no need to update state for the last time as end_test would do it
            if self.loop_count < self.MAX_LOOP_COUNT:
                self.update_state()
            #for debug info print every loop info
            print "\n\n loop {} result:\n {}----->".format(self.loop_count,self.result)
            self.loop_count += 1
        # need save the new test result when test finished
        self.globalState.save_test_result()

    def check_tablet_device(self):
        # adb test
        command = "lsusb"
        lsusb = helpers.get_answer_from_cmd(command)
        command = "adb devices"
        adb_output = helpers.get_answer_from_cmd(command)
        adb_lines = adb_output.split("\n")
        # tablet
        if self.TABLET_LINE_STR or "2207:0013" in lsusb:
            self.tablet_lsusb = True
            # adb test
            if len(adb_lines) > 3 and "????" not in adb_output:
                self.tablet_adb = True
                if not self.tablet_device_name:
                    self.tablet_device_name = helpers.get_android_serial()

                #get the tablet model info
                get_tablet_model_command = "adb -s {} shell getprop ro.build.fingerprint".format(
                    self.tablet_device_name)
                self.tablet_model_info = helpers.get_answer_from_cmd(get_tablet_model_command)
                if config.KEY_WORD_FOR_V3_TABLET in self.tablet_model_info:
                    self.model_name = config.MODULE_NAME_V3
            else:
                self.tablet_adb = False
        else:
            self.tablet_lsusb = False
            self.tablet_adb = False

    def getMAC_address_wifi(self):
        command = "adb -s {} shell cat /sys/class/net/wlan0/address".format(self.tablet_device_name)
        mac_wifi_address = helpers.get_answer_from_cmd(command)
        print "getMAC_address_wifi command:{} result:{}".format(command,mac_wifi_address)
        return mac_wifi_address

    def getBluetooth_address(self):
        #command = "adb -s {} shell settings get secure bluetooth_address".format(self.tablet_device_name)
        command ="adb -s {} shell settings get secure bluetooth_address".format(self.tablet_device_name)
        bluetooth_address = helpers.get_answer_from_cmd(command)
        print "getBluetooth_address command:{} result:{}".format(command,bluetooth_address)
        return bluetooth_address

    def end_test(self):
        self.stop_subscribers()
        super(ATPConnections, self).end_test()

    def create_subscribers(self):
        # self.stSensor_sub = zmqSubscriber("/Motherboard/tof", STRangeARR_MultiZone, self.stSensor_version_callback)
        self.head_sub = zmqSubscriber("Head/advanceStatus", headStatus, self.head_version_callback)

        self.tilt_sub = zmqSubscriber("Tilt/advance_status", tiltAdvanceStatus, self.tilt_version_callback)
        self.mdb_sub = zmqSubscriber("Motherboard/mbAdvanceStatus", mbAdvanceStatus, self.motherbd_version_callback)
        self.tof_bottom_sub = zmqSubscriber("TOF_bottom/samples", STRangeARR_MultiZone, self.bottom_st_Sensor_callback)
        # self.lidar_sub=zmqSubscriber("Lidar/lidar_status", lidarStatus, self.lidar_version_callback)
        self.syscommand_sub = zmqSubscriber("syscommand", nodeCommand, self.syscommand_callback)

    def stop_subscribers(self):
        self.head_sub.unregister()
        self.tilt_sub.unregister()
        self.mdb_sub.unregister()

    def validate_hardware_config(self,hardware_config_dic):
        if hardware_config_dic[config.LIDAR_MODULE] != self.roboxHelper.getLidarType():
            self.module_config_is_correct=False
            self.result += "LIDAR_MODULE -- Expect:({}) --- OnBoard:({})".format(hardware_config_dic[config.LIDAR_MODULE],self.roboxHelper.getLidarType())
            self.result += "\n"
            print "LIDAR_MODULE is incorrect"
        
        if hardware_config_dic[config.GROUND_CAM_MODULE] != self.roboxHelper.getGroundTOFCameraType():
            self.module_config_is_correct=False
            self.result += "GROUND CAMERA_MODULE -- Expect:({}) --- OnBoard:({})".format(hardware_config_dic[config.GROUND_CAM_MODULE],self.roboxHelper.getGroundTOFCameraType())
            self.result += "\n"
            print "GROUND CAMERA_MODULE is incorrect"

        if hardware_config_dic[config.HEAD_CAM_MODULE] != self.roboxHelper.getHeadTOFCameraType():
            self.module_config_is_correct=False
            self.result += "HEAD_CAM_MODULE -- Expect:({}) --- OnBoard:({})".format(hardware_config_dic[config.HEAD_CAM_MODULE],self.roboxHelper.getHeadTOFCameraType())
            self.result += "\n"
            print "HEAD_CAM_MODULE is incorrect"

        if hardware_config_dic[config.TABLET_MODEL] not in self.tablet_model_info:
            self.firmware_version_isok = False
            self.result += "TABLET_MODULE -- Expect:({}) --- OnBoard:({})".format(hardware_config_dic[config.TABLET_MODEL], self.tablet_model_info)
            self.result += "\n"
            print "tablet model is incorrect"
        #update model.txt
        else:
            print "tablet model validate succussfully and update model.txt"
            helpers.update_model_name(self.model_name)
            
        if hardware_config_dic[config.CLIFF_SENSOR_MODULE] == "1":
            self.cliff_test = True
        if hardware_config_dic[config.BACK_TRAY_CHARGE_MODULE] == "wireless_chager":
            self.wireless_chager =True
        if hardware_config_dic[config.BACK_TRAY_CHARGE_MODULE] == "top_power_12v":
            self.top_power_12v =True
        if hardware_config_dic[config.HEAD_METHOD_SUNNY_RGB_CAM_MODULE] == "1":
            self.head_method_sunny_rgb =True
        if hardware_config_dic[config.HEAD_CAM_MODULE] == "head_orbbec_tof":
            self.is_head_orbbec_tof =True

        if hardware_config_dic[config.GROUND_CAM_MODULE] == "ground_orbbec_tof":
            self.is_ground_orbbec_tof =True
            
        if self.module_config_is_correct == False:
            self.firmware_version_isok = False
        
        # self.tablet_name_connection=helpers.get_android_serial()
        # if hardware_config_dic["5G_MODULE"] == "1":
        #     command="adb -s {} push {} {}".format(self.tablet_name_connection,config.TABLET_5G_MODULE_PATH,"/sdcard/")
        #     push_result_process=subprocess.Popen(command, stdout=subprocess.PIPE, shell=True)
        #     while True:
        #         output = push_result_process.stdout.readline()
        #         self.log_to_screen(output)
        #         if output == '' and push_result_process.poll() is not None:
        #             break
        # else:
        #     command="adb -s {} rm /sdcard/{}".format(self.tablet_name_connection,config.TABLET_5G_MODULE_PATH)
        #     push_result_process=subprocess.Popen(command, stdout=subprocess.PIPE, shell=True)
    




    def start_calibration(self):
        # over write
        self.start_test()

    def start_test(self):
        # over write
        self.resetParams()
        self.create_subscribers()

        #mb test, head test
        if config.TEST_MODE==config.TEST_MODE_MB:
            self.get_board_version()
            while True:
                self.get_board_version()
                if self.board_version:
                    self.validate_image(self.board_version)
                if self.firmware_version_isok and self.board_version and self.motherbd_version and 'nknow' not in self.motherbd_version:
                    break
                sleep(1)
                print "mb test is not ready...."
            print "boardv_version:{} motherboard_version:{} -->image validate result:{}".format(self.board_version,self.motherbd_version,self.firmware_version_isok) 
            #self.update_version_lable("mb",self.motherbd_version+" "+self.board_version)
            
            self.check_devices()
            self.end_test()
            #sleep(2)
            self.update_version_lable("mb",self.motherbd_version+"--board_version:"+" "+self.board_version,self.PATH_TEST_DICT)
            return
        if config.TEST_MODE==config.TEST_MODE_HEAD:
            while True:
                if self.head_version and 'nknow' not in self.head_version:
                    break
                sleep(1)
                print "head_version:{}".format(self.head_version)
                self.update_version_lable("head",self.head_version)
            self.end_test()
            return

        self.check_temi_launcher_version_loop()
        if self.versionName_cn:
            self.load_firmware_version_config(self.versionName_cn)
            self.push_version_json_to_tablet(config.CH_JSON_VERSION_PATH)
        elif self.versionName_eng:
            self.load_firmware_version_config(self.versionName_eng)
            self.push_version_json_to_tablet(config.EN_JSON_VERSION_PATH)
            # TODO uninstall youtube and io.firedome
            
    

        #define the tablet version in version_ch.json or version_en.json
        #self.update_tablet_test_result_file()

              
        self.check_all_versions_loop()

        #load the hardware and validate it
        hardware_config_dic = self.load_harware_config()
        self.validate_hardware_config(hardware_config_dic)

        self.print_summary_test_result()
        
        # uninstall apk
        self.uninstall_some_apk()
        

        self.end_test()

    
    def uninstall_some_apk(self):
        youtube = config.APP_YOUTUBE_VER
        firedome = config.APP_IO_FIREDOME_CN
        
        command = "adb -s {} shell pm list packages | grep {}".format(self.tablet_device_name,youtube)
        youtube_result = helpers.get_answer_from_cmd(command)
        
        youtube_number = len(youtube_result.decode("utf-8").splitlines())
        if youtube_number == 2:
            uninstall_command = "adb -s {} uninstall {}".format(self.tablet_device_name,config.APP_YOUTUBE_VER)
            process = subprocess.Popen(['xterm', '-e', uninstall_command], stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                                   stdin=subprocess.PIPE)
            print("uninstall youtube:{}".format(process.wait()))
            
        
        command = "adb -s {} shell pm list packages | grep {}".format(self.tablet_device_name,firedome)
        firedome_result = helpers.get_answer_from_cmd(command)
        firedome_number = len(firedome_result.decode("utf-8").splitlines())
        if firedome_number == 1:
            uninstall_command = "adb -s {} uninstall {}".format(self.tablet_device_name,config.APP_IO_FIREDOME_CN)
            process = subprocess.Popen(['xterm', '-e', uninstall_command], stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                                   stdin=subprocess.PIPE)
            print("uninstall firedome:{}".format(process.wait()))
        
            
        
        
        
        
    
    def push_version_json_to_tablet(self,file_path):
        #change android_tablet_test.txt
        # expected_tablet_firmware_version=self.tablet_app_version_dic[config.LUCKY_STAR_TABLET_VER]
        # print "expected_tablet_firmware_version:{}".format(expected_tablet_firmware_version)
        # #for android_tools apk test to check the expected version
        # helpers.updateFileContent(config.APP_TABLET_RESULT_PATH,'version="{}"\n'.format(expected_tablet_firmware_version),0)
        command="adb -s {} push {} {}".format(self.tablet_device_name,file_path,config.TABLET_VERSION_JSON_LOCATION)
        push_result_process=subprocess.Popen(command, stdout=subprocess.PIPE, shell=True)
        while True:
            output = push_result_process.stdout.readline()
            self.log_to_screen(output)
            if output == '' and push_result_process.poll() is not None:
                break

        

    def check_temi_launcher_version_loop(self):
        self.couter=0
        self.versionName_cn=""
        self.versionName_eng=""
        self.globalState.mac_wifi_address=""

        while self.couter<self.MAX_LOOP_COUNT:
            #get tablet device name
            self.tablet_device_name=helpers.get_android_serial()
            print "tablet_device_name:{}".format(self.tablet_device_name)
            sleep(2)
            self.couter=self.couter+1
            if not self.tablet_device_name:
                continue
            #get launcher version
            self.versionName_cn=self.get_app_version_Name(config.TEMI_LAUNCHER_VERSION_CN)
            self.versionName_eng=self.get_app_version_Name(config.TEMI_LAUNCHER_VERSION)
            if not self.versionName_cn and not self.versionName_eng:
                continue

            #update bluetooth address here
            # self.update_bluetooth_mac_address()
            # if not self.bluetoolth_address_ok:
            #     continue 
                
            #get BT and WIFI address

            #TODO now bluetooth address can't use
            self.globalState.bluetooth_address=self.getBluetooth_address()
            print ("bluethooth address:{}====".format(self.globalState.bluetooth_address))
            if not self.globalState.bluetooth_address:
                continue

            self.globalState.mac_wifi_address=self.getMAC_address_wifi()
            if not self.globalState.mac_wifi_address:
                continue     
            #check all the field if is expected

            # TODO should modify blue
            #if (self.versionName_cn or self.versionName_eng) and self.globalState.mac_wifi_address and self.globalState.bluetooth_address and self.bluetoolth_address_ok:
            if (self.versionName_cn or self.versionName_eng) and self.globalState.mac_wifi_address and self.globalState.bluetooth_address:    
                break

        if self.couter>=self.MAX_LOOP_COUNT:
            self.show_user_instruction("please check tablet device and wifi mac,bluetooth address and try again")
            return

        #update bluetooth address here
        #os.system("bash {} {}".format(config.FIX_ANDROID_BT_MAC_FILE_PATH,self.tablet_device_name))

        print "verionName_cn:{}".format(self.versionName_cn)
        print "verionName_eng:{}".format(self.versionName_eng)


    def check_devices(self):
        for key in self.PATH_TEST_DICT:
            print "{}:{}".format(key, self.PATH_TEST_DICT[key])
            # only test failed items
            if not self.PATH_TEST_DICT[key]:
                value = os.path.exists(key)      
                self.PATH_TEST_DICT[key] = value
        
        if self.is_ground_inmotion_tof:
            value = os.path.exists("/dev/groundcam")
            self.PATH_TEST_DICT["/dev/groundcam"] = value
        else:
            self.PATH_TEST_DICT["/dev/groundcam"] = True

        if self.is_head_inmotion_tof:
            value = os.path.exists("/dev/headcam_depth")
            self.PATH_TEST_DICT["/dev/headcam_depth"] = value
        else:
            self.PATH_TEST_DICT["/dev/headcam_depth"] = True
            self.PATH_TEST_DICT["/dev/headcam_rgb"] = True



    def update_bluetooth_mac_address(self):
        command="bash {} {}".format(config.FIX_ANDROID_BT_MAC_FILE_PATH,self.tablet_device_name)
        process = subprocess.Popen(command, shell=True, stdout=subprocess.PIPE)
        while True:
            output = process.stdout.readline()
            if output == '' and process.poll() is not None:
                break
            if "already exist" in output:
                self.bluetoolth_address_ok=True


    # def install_android_app(self,android_serial,app_path):
    #     command="adb -s {} install -r {}".format(android_serial,app_path)
    #     print "install_android_app:{}".format(command)
    #     apk_install_process = subprocess.Popen(['xterm', '-e', command], stdout=subprocess.PIPE, stderr=subprocess.PIPE, stdin=subprocess.PIPE)
    #     # wait for adb install finish
    #     apk_install_process.wait()

    def firmware_update(self, key):
        logs = ""
        logs += "\n ======\nStart Firmware Update for {} - {}".format(key, self.globalState.firmware_versions_dict[key])
        self.show_user_instruction(logs)

        # init corresponding node
        if key == config.MB_VERSION:
            fw_file_key = "MB_"
        elif key == config.AUDIO_TILT_VERSION:
            fw_file_key = "Tilt_"
        elif key == config.HEAD_VERSION:
            fw_file_key = "Head_"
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
            self.show_user_instruction(logs)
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
        else:
            print "firmware_update NOT SUPPORTED"
            return

        print "start update " + fw_file
        logs += "\n ======\nFW FILE:  " + fw_file
        self.show_user_instruction(logs)
        # check the fucking md5sum
        hash_md5 = hashlib.md5()
        with open(fw_file, "rb") as f:
            for chunk in iter(lambda: f.read(4096), b""):
                hash_md5.update(chunk)
        calculated_md5 = hash_md5.hexdigest()
        expected_md5 = fw_file.split('_')[-1].split('.')[0]
        if calculated_md5 == expected_md5:
            logs += "\n ======\n MD5 Check pass"
            self.show_user_instruction(logs)
        else:
            logs += "\n ======\n File error: expected - {}; calculated - {}".format(expected_md5, calculated_md5)
            print logs
            self.show_user_instruction(logs)
            return

        self.stop_subscribers()

        # stop the fucking nodes
        logs += "\n ======\nstop_node_command:  " + stop_node_command
        self.show_user_instruction(logs)
        process = subprocess.Popen(stop_node_command, shell=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
        while True:
            output = process.stdout.readline()
            if output == '' and process.poll() is not None:
                break
            if output:
                print output.strip()
                logs += "\n" + output.strip()
                self.show_user_instruction(logs)
        self.show_user_instruction(logs)

        # start updating process
        logs += "\n ======\n fw_update_command:  " + fw_update_command
        logs += "\n ======\n updating..."
        self.show_user_instruction(logs)
        process = subprocess.Popen(['xterm', '-e', fw_update_command], stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                                   stdin=subprocess.PIPE)
        logs += "\n fw update output: {}".format(process.wait())
        # print logs
        self.show_user_instruction(logs)

        # start the node again
        logs += "\n ======\ Start Node Again:  " + start_new_node_name
        self.show_user_instruction(logs)
        command = 'source ~/workspace/Robox/ROS/ws/devel/setup.bash; rosrun {} {}_node; sleep 3'.format(
            start_new_node_name, start_new_node_name)
        # print command
        process = subprocess.Popen(['xterm', '-e', command], stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                                   stdin=subprocess.PIPE)
        # print process.communicate()
        self.globalState.firmware_versions_dict[key] = 'unknown'
        if key == config.MB_VERSION:
            self.motherbd_version = ""
        elif key == config.AUDIO_TILT_VERSION:
            self.tilt_version = ""
        elif key == config.HEAD_VERSION:
            self.head_version = ""
        elif key == config.BOTTOM_ST_VERSION:
            self.bottom_st_version = ""
        elif key == config.BOTTOM_ST_BOOTLOADER_VERSION:
            self.bottom_st_bootloader_version = ""

        self.create_subscribers()

    def app_update(self, key):
        if self.loop_count < 2:
            # first runs are using to check adb, not really reading app versions
            return
        

        logs = ""
        logs += "\n ======\nStart APP Update for {} - {}".format(key, self.globalState.firmware_versions_dict[key])
        self.show_user_instruction(logs)
        app_file = None
        for file in os.listdir(self.latest_app_dir_path):
            if file.startswith(key):
                app_file = os.path.join(self.latest_app_dir_path, file)
                break
        if not app_file or not os.path.isfile(app_file):
            logs += "\n Can NOT find app file for {} - {}".format(key, app_file)
            print logs
            self.show_user_instruction(logs)
            return

        # TODO delete APP_CAPTIVE_POARTAL_VER
        #for apk com.robotemi.launcher.captiveportal
        # if config.APP_CAPTIVE_POARTAL_VER == key:
        #     uninstall_command = "adb -s {} uninstall {}".format(self.tablet_device_name,config.APP_CAPTIVE_POARTAL_VER)
        #     process = subprocess.Popen(['xterm', '-e', uninstall_command], stdout=subprocess.PIPE, stderr=subprocess.PIPE,
        #                            stdin=subprocess.PIPE)

        update_command = "adb -s {} install -r -d {}".format(self.tablet_device_name,app_file)
        process = subprocess.Popen(['xterm', '-e', update_command], stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                                   stdin=subprocess.PIPE)
        logs += "\n fw update output: {}".format(process.wait())
        # print logs
        self.show_user_instruction(logs)
        self.globalState.firmware_versions_dict[key] = 'unknown'

    def checkfirmwareVersions(self):
        if not self.hcam_version:
            if self.is_head_inmotion_tof:
                self.get_inmotion_hcam_version()
            else:
                self.get_orbbec_hcam_version()
        if self.hcam_version and 'nknow' not in self.hcam_version:
                self.globalState.firmware_versions_dict[config.HEAD_TOF_VERSION] = self.hcam_version

        if not self.gcam_version:
            self.get_gcam_version()
        if self.gcam_version and 'nknow' not in self.gcam_version:
            self.globalState.firmware_versions_dict[config.BOTTOM_TOF_VERSION] = self.gcam_version

        if self.head_version and 'nknow' not in self.head_version:
            self.globalState.firmware_versions_dict[config.HEAD_VERSION] = self.head_version
        if self.motherbd_version and 'nknow' not in self.motherbd_version:
            self.globalState.firmware_versions_dict[config.MB_VERSION] = self.motherbd_version
        if self.tilt_version and 'nknow' not in self.tilt_version:
            self.globalState.firmware_versions_dict[config.AUDIO_TILT_VERSION] = self.tilt_version
        if self.lidar_version and 'nknow' not in self.lidar_version:
            self.globalState.firmware_versions_dict[config.LIDAR_VERSION] = self.lidar_version

        if self.bottom_st_version and 'nknow' not in self.bottom_st_version:
            self.globalState.firmware_versions_dict[config.BOTTOM_ST_VERSION] = self.bottom_st_version
        if self.bottom_st_bootloader_version and 'nknow' not in self.bottom_st_bootloader_version:
            self.globalState.firmware_versions_dict[config.BOTTOM_ST_BOOTLOADER_VERSION] = self.bottom_st_bootloader_version
        if not self.board_version:
            self.get_board_version()
        #self.firmware_version_isok = True
        self.flag_catagery =True
    
  
        for key in self.firmvare_version_dic:
            if key not in self.globalState.firmware_versions_dict:
                self.globalState.firmware_versions_dict[key] = 'unknown'
                
            #for debug info 
            print "{} expected -->{} actaul:-->{}".format(key,self.firmvare_version_dic[key],self.globalState.firmware_versions_dict[key])
            if (key!=config.BOTTOM_ST_BOOTLOADER_VERSION and self.firmvare_version_dic[key] != self.globalState.firmware_versions_dict[key])\
                or (key==config.BOTTOM_ST_BOOTLOADER_VERSION and (self.firmvare_version_dic[key] not in self.globalState.firmware_versions_dict[key])):
                
                if self.flag_catagery:
                    self.flag_catagery = False
                    self.result += "====Firmware Version(固件版本)====\n"
                self.result += "{} - Expected({}); OnBoard({})\n".format(key, self.firmvare_version_dic[key],
                                                                         self.globalState.firmware_versions_dict[key])
                self.firmware_version_isok = False

                # auto update for motherboard, tilt, head
                if self.globalState.firmware_versions_dict[key] \
                        and self.globalState.firmware_versions_dict[key] != 'unknown' \
                        and key in [config.HEAD_VERSION, config.AUDIO_TILT_VERSION,config.MB_VERSION]:
                    self.firmware_update(key)
                    # return to start again so it won't output the old stuff
                    break

        #=====================================================================================
        #board vertion control and image control (for ddr3, frequency:666000000 ,ddr4:856000000)
        if not self.board_version:
            print "board_version must to a known verion-->[0,1]"
            self.firmware_version_isok = False
            self.result += "board_version: - Expected(0||1); OnBoard({})\n".format(self.board_version)
            #self.result +="board_version must to a known verion-->[0,1]"
        else:
            self.validate_image(self.board_version)
        #=================================================================

    def validate_image(self,board_version):
        command="echo {} |sudo -S cat /sys/kernel/debug/clk/clk_summary | grep sclk_ddrc".format(config.SUDO_PASSWORD)
        frequency_info = helpers.get_answer_from_cmd(command)
        if board_version==config.OLD_MB_VERSION:
            if config.OLD_MB_DDR3_FREQUENCY not in frequency_info:
                self.firmware_version_isok = False
                self.result += "DDR INFO - Expected({}); OnBoard({})\n".format(config.OLD_MB_DDR3_FREQUENCY,frequency_info)
        elif board_version==config.NEW_MB_VERSION:
            if config.NEW_MB_DDR4_FREQUENCY not in frequency_info:
                self.firmware_version_isok = False
                self.result += "DDR INFO: - Expected({}); OnBoard({})\n".format(config.NEW_MB_DDR4_FREQUENCY,frequency_info)

    def check_memory_size(self):
        memery_cmd = 'echo $(($(getconf _PHYS_PAGES) * $(getconf PAGE_SIZE) / (1024)))'
        memery_size = helpers.get_answer_from_cmd(memery_cmd)
        if int(memery_size) < config.MOTHERBOARD_MEMORY_SIZE:
            self.firmware_version_isok = False
            self.result += "Memory size - Expected({}); OnBoard({})\n".format(config.MOTHERBOARD_MEMORY_SIZE,memery_size)
    
    def check_motherboard_GPU(self):
        gpu_path = config.MB_GPU_FREQ_PATH
        if not os.path.exists(gpu_path):
            self.firmware_version_isok = False
            self.result += "Motherboard GPU check FAIL\n"

    def get_board_version(self):
        self.roboxHelper.pub_sys_command(config.CLIFF_GET_VALUE_CMD)

    def check_tablet_firmware_apps_version(self): 
        for item in self.category_tablet_app_dic:
            # get apps version
            if item != config.LUCKY_STAR_TABLET_VER:
                if (item in self.globalState.firmware_versions_dict.keys() and self.globalState.firmware_versions_dict[item]=="unknown") \
                    or (item not in self.globalState.firmware_versions_dict.keys()):
                    self.globalState.firmware_versions_dict[item] = self.get_app_versionCode(item)
            #get android firmware version
            else:
                if (item in self.globalState.firmware_versions_dict.keys() and self.globalState.firmware_versions_dict[item]=="unknown") \
                    or (item not in self.globalState.firmware_versions_dict.keys()):
                    #command = "adb -s {} shell getprop ro.build.display.id".format(self.tablet_device_name)
                    # TV tablet firmware version
                    command = "adb -s {} shell getprop ro.build.version.incremental".format(self.tablet_device_name)
                    lucky_star_tablet_ver = helpers.get_answer_from_cmd(command)
                   
                    if lucky_star_tablet_ver:
                        lucky_star_tablet_ver = lucky_star_tablet_ver.split(".")[2] 
                    self.globalState.firmware_versions_dict[config.LUCKY_STAR_TABLET_VER] = lucky_star_tablet_ver

        self.flag_catagery = True
        #we need to change the expected firmware version according to tablet type
        if self.model_name == config.MODULE_NAME_V3:
            if self.versionName_eng:
                self.tablet_app_version_dic[config.LUCKY_STAR_TABLET_VER] = ATPConnections.TABLET_TVA1325G_EXPECT_VERSION_EN
            if self.versionName_cn:
                self.tablet_app_version_dic[config.LUCKY_STAR_TABLET_VER] = ATPConnections.TABLET_TVA1325G_EXPECT_VERSION_CN
        for key in self.tablet_app_version_dic:
            if key not in self.globalState.firmware_versions_dict:
                self.globalState.firmware_versions_dict[key] = 'unknown'
            print "android app: {} ---->expected:{} - actual:{}".format(key, self.tablet_app_version_dic[key], self.globalState.firmware_versions_dict[key])
            if self.tablet_app_version_dic[key] != self.globalState.firmware_versions_dict[key]:
                if self.flag_catagery:
                    self.result += "======Android Apps Version（平板apps版本）=======\n"
                    self.flag_catagery = False
                self.result += "{} - Expected({}); OnBoard({})\n".format(key, self.tablet_app_version_dic[key],
                                                                        self.globalState.firmware_versions_dict[key])
                self.firmware_version_isok = False
                #ignore tablet firmware update
                if key==config.LUCKY_STAR_TABLET_VER and self.tablet_app_version_dic[key] != self.globalState.firmware_versions_dict[key]:
                    #self.show_user_instruction("\n TABLET version not right \n")
                    print "\ntablet fw version is not right, but we do not update on here\n"
                else:
                    self.app_update(key)
                #break
        self.result += "\n"



    def print_summary_test_result(self):
        self.result += "\n"
        if self.firmware_version_isok == False:
            self.result += "=================\n"
            self.result += "Version NOT correct!(版本不正确)" 
            self.show_user_instruction(self.result)
        else:
            self.result += "Versions are correct!(版本正确)"
            self.show_user_instruction(self.result)
        print self.result


    def load_firmware_version_config(self, launcher_version_name):
        if "chinaTencent" in launcher_version_name:
            self.category_tablet_app_dic=self.CATEGORY_TABLET_APP_VERTION_CN
            file_path =config.FIRMWARE_VERSION_FILE_PATH_CN
            self.latest_app_dir_path=os.path.join(config.LATEST_APP_CN_DIR)
            
        if "usa" in launcher_version_name:
            self.category_tablet_app_dic=self.CATEGORY_TABLET_APP_VERTION
            file_path =config.FIRMWARE_VERSION_FILE_PATH
            self.latest_app_dir_path=os.path.join(config.LATEST_APP_EN_DIR)

        if not os.path.isfile(file_path):
            self.firmvare_version_dic = {}
            return None
        try:
            file_ob = open(file_path, 'r')
            lines = file_ob.readlines()
            self.firmvare_version_dic = {}
            for line in lines:
                line = line.strip(" ;,\n")
                if line == "":
                    continue
                item = line.split("=")
                if len(item) != 2:
                    raise Exception("Invalid arguments in config {}".format(line))
                param = item[0]
                val = item[1]
                if param in self.CATEGORY_FIRMWARE_VERTION:
                    self.firmvare_version_dic[param] = val
                    if param == "head_tof_version" and self.is_head_inmotion_tof == False:
                        head_command = "lsusb | grep 2bc5:060e | grep 001"
                        result = helpers.get_answer_from_cmd(head_command)
                        if result:
                            self.firmvare_version_dic[param] = ATPConnections.HEAD_GROUND_ORBBEC_TOF_EXPECT_OLD_VERSION
                        else:
                            self.firmvare_version_dic[param] = ATPConnections.HEAD_GROUND_ORBBEC_TOF_EXPECT_VERSION
                    if param == "bottom_tof_version" and self.is_ground_inmotion_tof == False:
                        head_command = "lsusb | grep 2bc5:060e | grep 005"
                        result = helpers.get_answer_from_cmd(head_command)
                        if result:
                            self.firmvare_version_dic[param] = ATPConnections.HEAD_GROUND_ORBBEC_TOF_EXPECT_OLD_VERSION
                        else:
                            self.firmvare_version_dic[param] = ATPConnections.HEAD_GROUND_ORBBEC_TOF_EXPECT_VERSION
                    
                    # if param == "head_tof_version" and self.is_head_inmotion_tof:
                    #     self.firmvare_version_dic[param] = val
                    
                    # if param == "bottom_tof_version" and self.is_ground_inmotion_tof:
                    #     self.firmvare_version_dic[param] = val

                elif param in self.CATEGORY_ROBOX_VERTION:
                    self.robox_version_dic[param] = val
                elif param in self.category_tablet_app_dic:
                    self.tablet_app_version_dic[param] = val
                elif param in self.CATEGORY_IMAGE_VERTION:
                    self.image_version_dic[param] = val
                else:
                    self.other_fields_dit[param] = val
            file_ob.close()
        except Exception as ex:
            raise ex

    def get_app_versionCode(self, app_name_ver):
        app_version = ""
        # command = "adb shell dumpsys package com.roboteam.teamy.youtubeskill.usa | grep versionCode"
        command = "adb -s {} shell dumpsys package {} | grep versionCode".format(self.tablet_device_name,app_name_ver)
        print "get_app_version command:{}".format(command)
        app_version = helpers.get_answer_from_cmd(command)
        #for debug info
        print "app_version string before spliting:{}".format(app_version)
        if app_name_ver == "com.google.android.inputmethod.latin":
            sdk_cout =app_version.count("versionCode")
            if sdk_cout >= 2:
                return "{} have two apk inside".format(app_name_ver)
        if app_version:
            app_version = app_version.strip().split(" ")[0].split("=")[1]
        print "{} : {}".format(app_name_ver, app_version)
        return app_version

    def get_app_version_Name(self, app_package_name):
        app_version_name = ""
        # command = "adb shell dumpsys package com.roboteam.teamy.youtubeskill.usa | grep versionCode"
        command = "adb -s {} shell dumpsys package {} | grep versionName".format(self.tablet_device_name,app_package_name)
        print "get_app_version_name command:{}".format(command)
        app_version = helpers.get_answer_from_cmd(command)
        #for debug info
        print "app_version string before spliting:{}".format(app_version)
        if app_version:
            app_version_name = app_version.strip().split("-")[1]
        #print "{} : {}".format(app_name_ver, app_version)
        return app_version_name
            
    def update_version_lable(self,lable_name,version,devices_dict={}):
        self.update_mb_head_version_ui_signal.emit(lable_name,version,devices_dict)

    def load_harware_config(self):
        return helpers.read_text_dictionary_file_into_dic2(config.HARDWARE_CONFIG_PATH)
