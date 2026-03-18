#!/bin/python
# encoding=utf-8

from __future__ import division

import json
import time
from PyQt5.QtGui import QPixmap, QIcon

from PyQt5.QtCore import Qt, QSize, QTimer
from PyQt5.uic import loadUi

from PyQt5.QtWidgets import QWidget, QMessageBox, QListWidgetItem, QInputDialog, QMainWindow, QAction, QMenu
import os
from atp.atp_back_st import ATPBackST
from atp.atp_balance import ATPBALANCE
from atp.atp_bottom_st import ATPBottomST
from atp.atp_connections import *
from atp.atp_connections import ATPConnections
from atp.atp_dock_charger import ATPDOCKCHARGER
from atp.atp_encoders import ATPEncoders
from atp.atp_gcam import ATPGCAM
from atp.atp_hcam import ATPHCAM
from atp.atp_head_button import ATPHEADBUTTON
from atp.atp_head_led import ATPHEADLED
from atp.atp_hrgb_orbbec import ATP_ORBBEC_HRGB
from atp.atp_hrg_sunny_method import ATPHRGBMETHODSUNNY
from atp.atp_mic_array import ATPMICArray
from atp.atp_motherboard_imu import ATPMotherboardIMU
from atp.atp_speakers import ATPSpeakers
from atp.atp_tilt import ATPTilt
from atp.atp_wireless_charge import ATPWIRELESS
from atp.atp_mb_fan import ATPMBFAN
# from head_rgb_camera.headrgb_section import HeadRGBSection
from base.global_state import GlobalState
from base.sensor_class import SensorBase
from dockstation.dock_station_section import ATPDOCKSTATION
from foxconn_mes.foxconn_service_qthread import FoxconnServiceQThread
#from ground_camera.groundcam_obstacle_section import GROUND_OBSTACLE_SECTION
#from head_tof_camera.headtof_section import HeadCamTOFSection
from head_tof_camera.headcam_tf_section import HEADCAM_TF_SECTION
from lidar.lidar_section import LidarSection
from mb_smt_test.smt_section import SMTTestSection
from test_item import TestItem
from utils.robox_helpers import RoboxHelpers
from atp.atp_tablet_tests import ATPTABLET_TESTS
from ground_camera.groundcam_tf_floor_section import GROUNDCAM_TF_FLOOR_SECTION
from atp.atp_cliff_sensor_calibration import ATP_CLIFF_SENSOR_CALIBRATION
from menu_tools import ToolsMenu
from menu_messages import MessagesMenu
from menu_fws import FWsMenu
from atp.atp_voltage_power import ATPVOLTAGEPOWER
from atp.atp_gcam_orbbec import ATP_ORBBEC_GRGB
#from utils.background_process import BackgroundProcess
# from rqt_gui_py.plugin import Plugin

class MainWin(QMainWindow):
    def initTestItems(self):
        print("current test mode is:{}".format(config.TEST_MODE))
        if config.TEST_MODE==config.TEST_MODE_TOP_GROUND_TF_CALIBRATION:
            test_items_lst=config._TEST_ITEMS_TOP_GROUND_TOF
        elif config.TEST_MODE == config.TEST_MODE_UPGRADE:
            test_items_lst = config._TEST_ITEMS_SOFTWARE_UPGRADE
            print("current test_items_lst:{}".format(test_items_lst))
        else:
            test_items_lst=config._TEST_ITEMS

        for test_name in test_items_lst:
            test_item = TestItem(test_name, None)
            self.mTestItemsList.append(test_item)

    def __init__(self):
        # launch all the needed nodes?
        super(MainWin, self).__init__()

        self.initMenu()
        self.mTestItemsList = []
        self.initTestItems()
        self.head_tof_launch = None
        self.ground_tof_launch = None
        self.launch_ground_node_once_flag = False
        self.mb_uploadThread=None
        self.mcliff_sensor_cal=None
        self.mWireless=None
        self.mATPGCAM=None
        self.bpower=None
        self.hrgb_method_sunny=None
        self.mATPConnections = ATPConnections()
        self.mATPConnections.update_state_signal.connect(self.update_connections_state)
        self.mATPConnections.show_instructions_signal.connect(self.show_instructions_callback)
        self.mATPConnections.update_mb_head_version_ui_signal.connect(self.update_version_ui_callback)
        self.mRobotSnAvailable = None
        self.auto_upload_finished=False
        self.is_ground_inmotion_tof = True
        self.is_head_inmotion_tof = True
        self.hrgb_orbbec = None
        self.validation_thread = None
        self.usb_board = False
        self.roboxHelper = RoboxHelpers()
        if self.roboxHelper.getGroundTOFCameraType() == config.GROUND_ORBBEC_TOF_CAMERA_TYPE:
            self.is_ground_inmotion_tof = False
        if self.roboxHelper.getHeadTOFCameraType() == config.HEAD_ORBBEC_TOF_CAMERA_TYPE:
            self.is_head_inmotion_tof = False
        self._widget = QWidget()
        ui_file = os.path.join(config.ROOT_DIR, 'ui', 'MainWin.ui')
        loadUi(ui_file, self._widget)
        self._widget.setObjectName('rosTestGraph')
        test_version = helpers.get_test_program_version()
        kernel_version=helpers.get_answer_from_cmd("uname -v")
        self.setWindowTitle(helpers.get_model_name() +" "+ test_version + "   "+kernel_version)
        # if context.serial_number() > 1:
        #     self._widget.setWindowTitle(self._widget.windowTitle() + (' (%d)' % context.serial_number()))
        self.mATPConnections.start()

        self.create_all_tests()
        self.mb_sn=""
        self.pre_test_name=""
        self.timer = QTimer()  # set up your QTimer
        self._widget.listWidget.setStyleSheet(""" 
                    QListWidget::item { border: 1px solid gray }""" +
                                              """QListWidget::item:selected{
                                                  background-color:#B6B6B6;
                                                  border: 0px;
                                              }""" +
                                              """QListWidget::item{ min-height:90px
                                              }"""
                                              )

        self._widget.listWidget.itemClicked.connect(self.on_row_Clicked)
        self._widget.listWidget.itemDoubleClicked.connect(self.on_row_doubleClick)
        self._widget.listWidget.currentRowChanged.connect(self.on_row_changed)
        self._widget.SECTION_TESTING_button.pressed.connect(self._SECTION_TESTING_test)
        # self._widget.mic_direction_next_btn.pressed.connect(self.mic_direction_next_btn_click)
        self._widget.upload_pushButton.pressed.connect(self.upload_button_click)
        self._widget.go_debug_station_btn.pressed.connect(self.go_debug_station_btn_click)
        self._widget.deploy_robox_button.pressed.connect(self.deploy_robox_click)
        self._widget.smt_testbtn.pressed.connect(self.smt_testbtn_click)
        self._widget.HeadTestBtn.pressed.connect(self.head_testbtn_click)
        self._widget.HeadTestBtn.setEnabled(False)
        self._widget.smt_testbtn.setEnabled(False)
        self._widget.headcard_sn_text.textChanged.connect(self.head_test_sn_text_changed)
        self._widget.mb_sn_lineEdit.textChanged.connect(self.mb_test_sn_text_changed)
        
        self._widget.head_test_result_upload_btn.pressed.connect(self.head_test_result_btn_click)
        self._widget.mb_test_result_upload_btn.pressed.connect(self.mb_test_result_btn_click)

        self._widget.head_test_result_upload_btn.setHidden(True)
        self._widget.mb_test_result_upload_btn.setHidden(True)


        self._widget.upload_pushButton.setEnabled(False)
        self._widget.deploy_robox_button.setEnabled(False)
        self._widget.SECTION_TESTING_button.setEnabled(False)

        self.mHeadButton.update_button_color_signal.connect(self.update_headButtons_color)

        self._widget.time_horizontalSlider.setRange(0, 60)
        self._widget.time_horizontalSlider.setSingleStep(self._widget.time_horizontalSlider.maximum() / 100.0)
        self._widget.time_horizontalSlider.valueChanged.connect(self.valueHandler)

        # get robot name
        robotName = helpers.get_robot_name()
        print robotName
        if robotName == config.DEFAULT_ROBOT_NAME:
            self._widget.robotTextEdit.setText("")
        else:
            self._widget.robotTextEdit.setText(robotName)
                    
        self.initQListWidget(self.mTestItemsList)
        self.validateRobotSN(self._widget.robotTextEdit.text())
        user_info=config.CONNECTION_USER_INFO
        # extra test item for Motherboard SMT
        if config.TEST_MODE == config.TEST_MODE_HEAD:
            user_info=config.BOX_BACK_HEAD_FUNCTION_USER_INFO
            self._widget.mb_test_ui.setVisible(False)
            self._widget.atp_test_widget.setVisible(False)
            self.set_button_test_view()
            self.mHeadButton.start()
        elif config.TEST_MODE == config.TEST_MODE_MB:
            self.setDefaultMbTestUI()
            self._widget.Head_test_ui.setVisible(False)
            self._widget.atp_test_widget.setVisible(False)
        elif config.TEST_MODE == config.TEST_MODE_FACTORY:
            self._widget.Head_test_ui.setVisible(False)
            self._widget.mb_test_ui.setVisible(False)
        elif config.TEST_MODE == config.TEST_MODE_REPAIR or config.TEST_MODE == config.TEST_MODE_TOP_GROUND_TF_CALIBRATION or config.TEST_MODE == config.TEST_MODE_DEBUG:
            # hide some itemsO
            self._widget.upload_pushButton.setVisible(False)
            self._widget.go_debug_station_btn.setVisible(False)
            self._widget.Head_test_ui.setVisible(False)
            self._widget.mb_test_ui.setVisible(False)
        elif config.TEST_MODE == config.TEST_MODE_UPGRADE:
            self._widget.Head_test_ui.setVisible(False)
            self._widget.mb_test_ui.setVisible(False)

        
        if config.TEST_MODE==config.TEST_MODE_TOP_GROUND_TF_CALIBRATION:
            self._widget.deploy_robox_button.setEnabled(True)
            self._widget.SECTION_TESTING_button.setEnabled(True)

        self.mDoubleClicked = False
        self.cbx_all_selected = True

        self._widget.setMinimumSize(1000, 600)
        self.setCentralWidget(self._widget)
        self.show_user_instruction(user_info)

        self.list_widget_current_row=0
        self._widget.SECTION_TESTING_button.setText('Start')

        

        #update test_items_len
        # self.mGlobal.test_items_len =self._widget.listWidget.count()
        # print "test_items_len:{}".format(self.mGlobal.test_items_len)

    def head_test_sn_text_changed(self):
        head_card_text=self._widget.headcard_sn_text.text()
        if len(head_card_text)==10:
            self.head_card_sn=head_card_text
            self.validation_thread = FoxconnServiceQThread("sn_validation", self.head_card_sn,"head mode")
            self.validation_thread.foxconn_service_finished_signal.connect(self.head_card_sn_validation_finished)
            self.validation_thread.start()

    def mb_test_sn_text_changed(self):
        mb_text=self._widget.mb_sn_lineEdit.text()
        if len(mb_text)==18:
            self.mb_sn=mb_text
            self.validation_thread = FoxconnServiceQThread("sn_validation", self.mb_sn,"mb mode")
            self.validation_thread.foxconn_service_finished_signal.connect(self.mb_sn_validation_finished)
            self.validation_thread.start()


    def head_test_result_btn_click(self):
        if not config.TEST_MODE_FORCE:
            self.uploadThread = FoxconnServiceQThread("upload",self.head_card_sn,config.TEST_MODE_HEAD)
            self.uploadThread.foxconn_service_finished_signal.connect(self.on_upload_finished)
            sleep(1)
            self.uploadThread.start()

    def mb_test_result_btn_click(self):
        userinfo = config.MB_TEST_USER_INFO
        self.show_user_instruction(userinfo)
        self.mb_uploadThread = FoxconnServiceQThread("upload",self.mb_sn,config.TEST_MODE_MB)
        self.mb_uploadThread.foxconn_service_finished_signal.connect(self.on_upload_finished)
        sleep(1)
        self.mb_uploadThread.start()

    def valueHandler(self, value):
        config.HEAD_TEST_TIME_DURATION = value * 60
        print "valueHandler:{}".format(value)

    def setDefaultMbTestUI(self):
        self._widget.cliff_sensor_cb.setVisible(False)
        self.setAllCheckBoxesState(True)
        self._widget.select_all_cbx.stateChanged.connect(
            lambda: self.select_all_cbx_clicked(self._widget.select_all_cbx))

    def select_all_cbx_clicked(self, btn):
        print "select_all_cbx_clicked"
        if self.cbx_all_selected:
            self.cbx_all_selected = False
        else:
            self.cbx_all_selected = True
        self.setAllCheckBoxesState(self.cbx_all_selected)

    def setAllCheckBoxesState(self, checked):
        for test in config.MB_TEST_ITEMS:
            if test==config.MB_TEST_NAME_IMU:
                self._widget.imu_test_cb.setChecked(checked)
            elif test==config.MB_TEST_NAME_ENCODER:
                self._widget.encoder_test_cb.setChecked(checked)
            elif test==config.MB_TEST_NAME_BOTTROM_ST:
                self._widget.st_test_cb.setChecked(checked)
            elif test==config.MB_TEST_NAME_LIDAR:
                self._widget.lidar_test_cb.setChecked(checked)
            elif test==config.MB_TEST_NAME_GCAM:
                self._widget.gcam_test_cb.setChecked(checked)
            elif test==config.MB_TEST_NAME_CLIFF:
                self._widget.cliff_sensor_cb.setChecked(checked)
            elif test==config.MB_DDR_TEST:
                self._widget.mb_ddr_cb.setChecked(checked)
            elif test==config.MB_TEST_NAME_TILT:
                self._widget.tilt_test_cb.setChecked(checked)
            elif test==config.MB_TEST_NAME_FAN:
                self._widget.fan_test_cbx.setChecked(checked)
            elif test==config.MB_TEST_NAME_HEAD_ORBBEC_CAMERA:
                self._widget.hcam_orbbec_rgb_test_cb.setChecked(checked)
        
        self._widget.select_all_cbx.setChecked(checked)

        

    def go_debug_station_btn_click(self):
        self.upload_button_click()

    def head_testbtn_click(self):
        userinfo = config.HEAD_TEST_USER_INFO
        self.show_user_instruction(userinfo)
        self.mSMTTestSection.update_state_signal.connect(self.section_state_callback)
        #self.mATPConnections.update_mb_head_version_ui_signal.connect(self.update_version_ui_callback)
        config.TEST_MODE = config.TEST_MODE_HEAD
        self.mSMTTestSection.start()
        self._widget.head_test_result.setText(config.TESTING)
        self._widget.head_test_result.setStyleSheet("color:yellow")

    def smt_testbtn_click(self):
        userinfo = config.MB_TEST_USER_INFO
        self.show_user_instruction(userinfo)
        self.imu_test_isChecked = self._widget.imu_test_cb.isChecked()
        self.encoder_test_isChecked = self._widget.encoder_test_cb.isChecked()
        self.st_test_isChecked = self._widget.st_test_cb.isChecked()
        self.lidar_tes_isChecked = self._widget.lidar_test_cb.isChecked()
        self.gcam_test_isChecked = self._widget.gcam_test_cb.isChecked()
        self.hcam_rgb_orbbec_isChecked = self._widget.hcam_orbbec_rgb_test_cb.isChecked()
        self.tilt_test_isChecked = self._widget.tilt_test_cb.isChecked()
        self.fan_test_isChecked = self._widget.fan_test_cbx.isChecked()
        self.cliff_sensor_isChecked = self._widget.cliff_sensor_cb.isChecked()
        #self.hcam_rgb_isChecked = self._widget.hcam_rgb_test_cb.isChecked()
        self.mb_drr_isChecked = self._widget.mb_ddr_cb.isChecked()

        if config.TEST_MODE == config.TEST_MODE_MB:
            self.mSMTTestSection = SMTTestSection(self.imu_test_isChecked, self.encoder_test_isChecked, self.st_test_isChecked,
                                                self.lidar_tes_isChecked, self.gcam_test_isChecked, self.hcam_rgb_orbbec_isChecked,
                                                self.tilt_test_isChecked,self.fan_test_isChecked,self.cliff_sensor_isChecked,self.mb_drr_isChecked,self.usb_board)
        

        self.mSMTTestSection.update_state_signal.connect(self.section_state_callback)

        self.mSMTTestSection.update_mb_test_ui_state_signal.connect(self.test_state_callback)
        #self.mATPConnections.update_mb_head_version_ui_signal.connect(self.update_version_ui_callback)

        self._widget.mb_test_result.setText(config.TESTING)
        self._widget.mb_test_result.setStyleSheet("color:yellow")
        self.mSMTTestSection.start()

    def update_version_ui_callback(self,lable_name,version,devices_dict):
        if lable_name=="head":
            self._widget.head_version_lable.setText("Head version:{}".format(version))
        elif lable_name=="mb":
            devices_info=""
            if (False not in devices_dict.values()) and version :
                self._widget.SECTION_TESTING_button.setText("Connection and FW Okay")
                self._widget.SECTION_TESTING_button.setStyleSheet("color:green")
            else:
                self._widget.SECTION_TESTING_button.setText("Connection and FW fail")
                self._widget.SECTION_TESTING_button.setStyleSheet("color:red")
            
            for key,value in devices_dict.items():
                devices_info+="{}---{}\n".format(key,value)
            devices_info+="Motherboard Fw:---{}\n".format(version)
            self._widget.section_new_details_text.setText(devices_info)


    #mainly update the test checkbox 
    def test_state_callback(self,test_name,result):
        if test_name==config.MB_TEST_NAME_IMU:
            self._widget.label_imu.setText(result)
            if result==config.TEST_RESULT_SUCCESS:
                self._widget.label_imu.setStyleSheet("color:green")
            else:
                self._widget.label_imu.setStyleSheet("color:red")

        elif test_name==config.MB_TEST_NAME_BOTTROM_ST:
            self._widget.label_st.setText(result)
            if result==config.TEST_RESULT_SUCCESS:
                self._widget.label_st.setStyleSheet("color:green")
            else:
                self._widget.label_st.setStyleSheet("color:red")

        elif test_name==config.MB_TEST_NAME_ENCODER:
            self._widget.label_encoder.setText(result)
            if result==config.TEST_RESULT_SUCCESS:
                self._widget.label_encoder.setStyleSheet("color:green")
            else:
                self._widget.label_encoder.setStyleSheet("color:red")

        elif test_name==config.MB_TEST_NAME_GCAM or test_name == config.MB_TEST_NAME_GROUND_ORBBEC_CAMERA:
            self._widget.label_gcam.setText(result)
            if result==config.TEST_RESULT_SUCCESS:
                self._widget.label_gcam.setStyleSheet("color:green")
            else:
                self._widget.label_gcam.setStyleSheet("color:red")

        elif test_name==config.MB_DDR_TEST:
            self._widget.label_mb_ddr.setText(result)
            if result==config.TEST_RESULT_SUCCESS:
                self._widget.label_mb_ddr.setStyleSheet("color:green")
            else:
                self._widget.label_mb_ddr.setStyleSheet("color:red")

        elif test_name == config.MB_TEST_NAME_HEAD_ORBBEC_CAMERA:
            self._widget.label_orbbec_hrgb_depth.setText(result)
            if result==config.TEST_RESULT_SUCCESS:
                self._widget.label_orbbec_hrgb_depth.setStyleSheet("color:green")
            else:
                self._widget.label_orbbec_hrgb_depth.setStyleSheet("color:red")

        elif test_name==config.MB_TEST_NAME_LIDAR:
            self._widget.label_lidar.setText(result)
            if result==config.TEST_RESULT_SUCCESS:
                self._widget.label_lidar.setStyleSheet("color:green")
            else:
                self._widget.label_lidar.setStyleSheet("color:red")

        elif test_name==config.MB_TEST_NAME_TILT:
            self._widget.label_tilt.setText(result)
            if result==config.TEST_RESULT_SUCCESS:
                self._widget.label_tilt.setStyleSheet("color:green")
            else:
                self._widget.label_tilt.setStyleSheet("color:red")

        elif test_name==config.MB_TEST_NAME_FAN:
            self._widget.label_fan.setText(result)
            if result==config.TEST_RESULT_SUCCESS:
                self._widget.label_fan.setStyleSheet("color:green")
            else:
                self._widget.label_fan.setStyleSheet("color:red")

        elif test_name==config.MB_TEST_NAME_CLIFF:
            self._widget.label_cliff.setText(result)
            if result==config.TEST_RESULT_SUCCESS:
                self._widget.label_cliff.setStyleSheet("color:green")
            else:
                self._widget.label_cliff.setStyleSheet("color:red")
        

    def update_headButtons_color(self, button_name):
        if button_name == config.BUTTON_MAIN:
            self._widget.mainbtn.setStyleSheet("background-color: green")
        elif button_name == config.BUTTON_MINUS:
            self._widget.btn_Volum_min.setStyleSheet("background-color: green")
        elif button_name == config.BUTTON_PLUS:
            self._widget.btn_Volum_plus.setStyleSheet("background-color: green")

    def update_button_state(self, allpass):
        print("==========update_button_state allpass:{}".format(allpass))
        if config.TEST_MODE == config.TEST_MODE_REPAIR or config.TEST_MODE == config.TEST_MODE_TOP_GROUND_TF_CALIBRATION :
           self._widget.deploy_robox_button.setEnabled(True)
        else:
            print("---------------------update_button_state allpass:{}".format(allpass))
            if allpass and self.mRobotSnAvailable and config.TEST_MODE != config.TEST_MODE_UPGRADE:
                #check mac wifi address and bluetooth if is empty
                if self.mGlobal.mac_wifi_address and self.mGlobal.bluetooth_address:
                    self.update_section_logs_section("wifi mac and bluetooth address are both ok!!!")
                    self._widget.deploy_robox_button.setEnabled(True)
                else:
                    self.update_section_logs_section("wifi mac or bluetooth address are not ok!!!")
            if allpass and self.mRobotSnAvailable and config.TEST_MODE == config.TEST_MODE_UPGRADE:
                self._widget.upload_pushButton.setEnabled(True)            


    def readline_callback(self, line):
        self.update_section_logs_section(line)
    
    def exit_callback(self):
        print "Let's check if this is printed before we actually finished the deploy.....FKFFFF"

    def deploy_robox_click(self):
        # if config.TEST_MODE!=config.TEST_MODE_TOP_GROUND_TF_CALIBRATION:
        #     #uninstall android_tools.apk
        #     self.clear_logs_screen()
        #     self.update_section_logs_section("==========Clear Andorid APPs==========")
        #     tablet_name=helpers.get_android_serial()
        #     if tablet_name:

        #          #delete test result file
        #         command="adb -s {} shell rm {}".format(tablet_name,"/sdcard/android_tablet_test.txt")
        #         popen = subprocess.Popen(command, stdout=subprocess.PIPE,shell=True)

        #         command="adb -s {} shell rm /sdcard/temi-videos/*".format(tablet_name)
        #         process = subprocess.Popen(command, stdout=subprocess.PIPE, shell=True)
        #         command="adb -s {} uninstall {}".format(tablet_name,config.ANDROID_TOOLS_PACKAGE_NAME)
        #         process = subprocess.Popen(command, stdout=subprocess.PIPE, shell=True)
        #         while True:
        #             output = process.stdout.readline()
        #             print output
        #             if output == '' and process.poll() is not None:
        #                 break
        #             if "Success" in output:
        #                 self.update_section_logs_section("uninstall android tools apk successfully")
        #             else:
        #                 self.update_section_logs_section("uninstall android tools apk failed")
        #                 return
        #     else:
        #         self.update_section_logs_section("uninstall android tools apk failed, NO android serial number.")
        #         return

        #check tfconfig.txt
        
        if not self.roboxHelper.validate_tfconfig():
            self.update_section_logs_section("some field values seem not right,Please Check the tfconfig.txt")
            return  
        # check if file exist
        self.update_section_logs_section("==========Start ROBOX Deploy==========") 
        if os.path.exists(config.DEPLOY_FRAMEWORK_FILE_PATH):
            #stop_robot first
            os.system('bash {}'.format(config.STOP_ROBOT_SCRIPT_PATH))
            latest_robox_folder = config.LATEST_ROBOX_DIR_FACTORY
            #latest_robox_folder = config.LATEST_ROBOX_DIR_FACTORY
            if config.TEST_MODE == config.TEST_MODE_REPAIR or config.TEST_MODE==config.TEST_MODE_TOP_GROUND_TF_CALIBRATION \
                or config.TEST_MODE == config.TEST_MODE_UDISK_OFFLINE:
                latest_robox_folder = config.LATEST_ROBOX_DIR_FACTORY
            command = 'echo {}|sudo -S bash {} {}'.format(config.SUDO_PASSWORD, config.DEPLOY_FRAMEWORK_FILE_PATH, latest_robox_folder)
            # os.system('echo {}|sudo -S sh {} {}'.format(config.SUDO_PASSWORD, config.DEPLOY_FRAMEWORK_FILE_PATH, latest_robox_folder))
            # command = "ls"
            #process = BackgroundProcess(command, readline_callback=self.readline_callback, exit_callback=self.exit_callback)
            process = subprocess.Popen(command, stdout=subprocess.PIPE, shell=True)        
            while True:
                output = process.stdout.readline()
                self.update_section_logs_section(output)
                if output == '' and process.poll() is not None:
                    break

                if output:
                    if "Robox deploying Failed" in output or "MD5SUM check failed" in output:
                        self._widget.upload_pushButton.setEnabled(False)
                        self._widget.deploy_robox_button.setStyleSheet("background-color: red")
                        return

            
            #print "Let's check if this is printed before we actually finished the deploy.....FKFFFF"
            self._widget.upload_pushButton.setEnabled(True)
            self._widget.deploy_robox_button.setStyleSheet("background-color: green")
            

            # check if deploy succeed TODO: better way, probably check if the atp ports in defines file
            # # if os.path.exists(config.DEPLOY_FRAMEWORK_FILE_PATH):
            # res_lst = helpers.get_topic_ports(config.TOPIC_LIDAR_SPEED_PERCENT_ATP)
            # self.update_section_logs_section("Try verify if we still have ATP topics: {} {}".format(config.DEFINES_TOPICS_FILE_PATH, res_lst))
            # # os.system('tail -n 10 {}'.format(config.DEFINES_TOPICS_FILE_PATH))
            # if res_lst:
            #     # if this script is still there, deployed failed
            #     self.update_section_logs_section("Deploy Failed!!!! WTF......")
            # else:
            #     self._widget.upload_pushButton.setEnabled(True)
            #     self.update_section_logs_section("==========End ROBOX Deploy=====Success=====")
        else:
            self.update_section_logs_section("Deploy script not exists... FAILED!!!!!!!!!!!")

    def upload_button_click(self):
        if config.TEST_MODE == config.TEST_MODE_UPGRADE:
            print("software upgrade uploading start....")
            self.uploadThread = FoxconnServiceQThread("upload",test_mode=config.TEST_MODE_UPGRADE)
        else:
            self.uploadThread = FoxconnServiceQThread()
        self.uploadThread.foxconn_service_finished_signal.connect(self.on_upload_finished)
        self.uploadThread.start()

    def on_upload_finished(self, result):
        if result == 0:
            details = "TestResult Upload Successfully!!!"
        else:
            details = "TestResult Upload failed!!!"
        msg = QMessageBox()
        msg.setText(details)
        msg.setWindowTitle("TestResult Upload")
        msg.exec_()

    '''def mic_direction_next_btn_click(self):
        print "mic_direction_next_btn_click"
        self.micIconIndex=self.micIconIndex+1
        if self.micIconIndex>7:
            self.micIconIndex=0
        self.section_object.globalState.mic_pos_index = self.micIconIndex
        self._widget.label_Mic_Arry.setPixmap(QPixmap(os.path.join(config.ROOT_DIR, 'resource', '{}.PNG'.format(self.micIconIndex))))
    '''

    def update_connections_state(self, test_name, statusID, details):
        #if config.TEST_MODE == config.TEST_MODE_MB and self.mATPConnections.board_version ==config.NEW_MB_VERSION:
        if config.TEST_MODE == config.TEST_MODE_MB:
            self._widget.cliff_sensor_cb.setVisible(True)
            self._widget.cliff_sensor_cb.setChecked(True)
            config.MB_TEST_ITEMS.append(config.MB_TEST_NAME_CLIFF)
        else:
            others_items =[]

            if self.mATPConnections.wireless_chager and self.mWireless==None:
                self.mWireless=ATPWIRELESS()
                test_item_wireless = TestItem(config.ATP_WIRELESS_TEST, None)
                self.mWireless.update_button_state_signal.connect(self.update_button_state)
                self.mTestItemsList.append(test_item_wireless)
                others_items.append(test_item_wireless)

            if self.mATPConnections.cliff_test and self.mcliff_sensor_cal==None and config.TEST_MODE != config.TEST_MODE_UPGRADE:
                self.mcliff_sensor_cal=ATP_CLIFF_SENSOR_CALIBRATION()
                test_item_cliff = TestItem(config.ATP_CLIFF_SNESOR_CALIBRATION, None)
                self.mcliff_sensor_cal.update_button_state_signal.connect(self.update_button_state)
                self.mTestItemsList.append(test_item_cliff)
                others_items.append(test_item_cliff)

            if self.mATPConnections.top_power_12v and self.bpower ==None and config.TEST_MODE != config.TEST_MODE_UPGRADE:
                self.bpower = ATPVOLTAGEPOWER()
                test_item_bpower = TestItem(config.ATP_VOLTAGE_POWER_TEST, None)
                self.bpower.update_button_state_signal.connect(self.update_button_state)
                self.mTestItemsList.append(test_item_bpower)
                others_items.append(test_item_bpower)

            if self.mATPConnections.head_method_sunny_rgb and self.hrgb_method_sunny == None:
                self.hrgb_method_sunny = ATPHRGBMETHODSUNNY()
                test_item_head_rgb = TestItem(config.ATP_HRGB_BASIC_TEST_METHOD_SUNNY, None)
                self.hrgb_method_sunny.update_button_state_signal.connect(self.update_button_state)
                self.mTestItemsList.append(test_item_head_rgb)
                others_items.append(test_item_head_rgb)

            #head orbbec rgb camera
            if self.mATPConnections.is_head_orbbec_tof and self.hrgb_orbbec ==None and config.TEST_MODE != config.TEST_MODE_UPGRADE:
                self.hrgb_orbbec = ATP_ORBBEC_HRGB()
                test_item_orbbec_head_rgb = TestItem(config.ATP_HRGB_BASIC_TEST_ORRBEC, None)
                self.hrgb_orbbec.update_button_state_signal.connect(self.update_button_state)
                self.mTestItemsList.append(test_item_orbbec_head_rgb)
                others_items.append(test_item_orbbec_head_rgb)
            
            #ground orbbec camera
            # if self.mATPConnections.is_ground_orbbec_tof and self.mATPGCAM == None:
            #     self.mATPGCAM = ATP_ORBBEC_GRGB()
            # else:
            #     self.mATPGCAM = ATPGCAM()
            # test_item_head_tof = TestItem(config.ATP_GCAM_BASIC_TEST, None)
            # self.mATPGCAM.update_button_state_signal.connect(self.update_button_state)
            # self.mTestItemsList.append(test_item_head_tof)
            # others_items.append(test_item_head_tof)


            self.initQListWidget(others_items)
            
            self._widget.listWidget.repaint()  

        self.mGlobal.test_items_len =self._widget.listWidget.count()

####################################################################################################################
        for testItem in self.mTestItemsList:
            if testItem.test_name == config.ATP_CONNECTIONS_TEST:
                testItem.update_status(self.mATPConnections.tablet_adb, "")
                # update icon
                testResult = self.mATPConnections.are_all_tests_ok()

                # only run this for one time,move to next test item
                if testResult:
                    self._widget.listWidget.item(0).setIcon(QIcon(QPixmap(config.TEST_RESULT_PASS_ICON_PATH)))
                    self.list_widget_current_row=1
                    self._widget.listWidget.setCurrentRow(1)
                    self.itemSelectedTimeoutAction()
                else:
                    if config.TEST_MODE != config.TEST_MODE_HEAD:
                        self._widget.listWidget.item(0).setIcon(QIcon(QPixmap(config.TEST_RESULT_FAIL_ICON_PATH)))
                        
                        if statusID == config.SECTION_END:
                            self._widget.SECTION_TESTING_button.setText("Refresh connection")
                            self._widget.SECTION_TESTING_button.setStyleSheet("background-color: red")
                            self._widget.SECTION_TESTING_button.setEnabled(True)
                        else:
                            self._widget.SECTION_TESTING_button.setText("Connecting....")
                            self._widget.SECTION_TESTING_button.setEnabled(False)
                            self._widget.SECTION_TESTING_button.setStyleSheet("background-color: yellow")
                    
            elif testItem.test_name == config.ATP_SPEAKERS_TEST:
                testItem.update_status(self.mATPConnections.tablet_adb, "")
            elif testItem.test_name == config.ATP_TABLET_TESTS:
                testItem.update_status(self.mATPConnections.tablet_adb, "")
            elif testItem.test_name == config.LIDAR_SENSOR_NAME:
                testItem.update_status(self.mATPConnections.PATH_TEST_DICT["/dev/ttyS0"],
                                       self.mATPConnections.lidar_version)
            elif testItem.test_name == config.ATP_GCAM_BASIC_TEST:
                testItem.update_status(self.mATPConnections.PATH_TEST_DICT["/dev/groundcam"],
                                       self.mATPConnections.gcam_version)
            elif testItem.test_name == config.ATP_HCAM_BASIC_TEST:
                testItem.update_status(self.mATPConnections.PATH_TEST_DICT["/dev/headcam_depth"],
                                       self.mATPConnections.hcam_version)
            elif testItem.test_name == config.ATP_TILT_TEST:
                # self._widget.SECTION_TESTING_button.setEnabled(self.mATPConnections.PATH_TEST_DICT["/dev/ttyS1"])
                testItem.update_status(self.mATPConnections.PATH_TEST_DICT["/dev/ttyS1"],
                                       self.mATPConnections.tilt_version)
            elif testItem.test_name in [config.ATP_ENCODERS_TEST, config.ATP_MB_IMU_TEST]:
                testItem.update_status(self.mATPConnections.PATH_TEST_DICT["/dev/ttyS4"],
                                       self.mATPConnections.motherbd_version)
            elif testItem.test_name == config.ATP_BOTTOM_RANGE_FINDERS:
                testItem.update_status(self.mATPConnections.PATH_TEST_DICT["/dev/ttyS3"],
                                       self.mATPConnections.bottom_st_version)
            elif testItem.test_name == config.ATP_BACKTRAY_RANGE_FINDERS:
                testItem.update_status(self.mATPConnections.PATH_TEST_DICT["/dev/ttyS1"], "")
            elif testItem.test_name == config.ATP_MICROPHONE_TEST:
                testItem.update_status(self.mATPConnections.PATH_TEST_DICT["/dev/ttyS1"],
                                       self.mATPConnections.head_version)
            elif testItem.test_name == config.ATP_HRGB_BASIC_TEST_METHOD_SUNNY or testItem.test_name == config.ATP_HRGB_BASIC_TEST_ORRBEC:
                testItem.update_status(self.mATPConnections.PATH_TEST_DICT["/dev/headcam_rgb"], "")
            elif testItem.test_name == config.GROUND_CAM_FLOOR_CALIBRATION:
                testItem.update_status(self.mATPConnections.PATH_TEST_DICT["/dev/groundcam"], self.mATPConnections.gcam_version)
            elif testItem.test_name == config.HEADCAM_SENSOR_NAME:
                testItem.update_status(self.mATPConnections.PATH_TEST_DICT["/dev/headcam_depth"], self.mATPConnections.hcam_version)
            elif testItem.test_name == config.ATP_CLIFF_SNESOR_CALIBRATION:
                testItem.update_status(True, self.mATPConnections.board_version)


        # update the robox deploy button
        self._widget.deploy_robox_button.setText("Deploy ROBOX (%s)" % (self.mATPConnections.robox_version))

        if self.mATPConnections.robox_version != "NOT_EXIST":
            if config.TEST_MODE == config.TEST_MODE_REPAIR or config.TEST_MODE == config.TEST_MODE_TOP_GROUND_TF_CALIBRATION:
                self._widget.deploy_robox_button.setEnabled(True)
            else:
                self._widget.deploy_robox_button.setEnabled(False)
        else:
            self._widget.deploy_robox_button.setEnabled(False)

    def disableQlistWidgetItems(self, qListWidge):
        #print "disableQlistWidgetItems"
        for i in range(qListWidge.count()):
            qListWidge.item(i).setFlags(Qt.NoItemFlags)

    def enableQlistWidgetItems(self, qListWidge):
        #print "enableQlistWidgetItems"
        for i in range(qListWidge.count()):
            qListWidge.item(i).setFlags(
                Qt.ItemIsEditable | Qt.ItemIsEnabled | Qt.ItemIsSelectable | Qt.ItemIsUserCheckable)

    def initQListWidget(self, mTestItemsList):
        # Robotrmi add on 20170704 for save robotname file begin
        self._widget.mRobotNameButton.clicked.connect(self.mRobotNameButtonOnClick)
        # Robotrmi add on 20170704 for save robotname file end
        self.mGlobal = GlobalState()
        for testItem in mTestItemsList:
            # Create QCustomQWidget
            testItem._myQCustomQWidget.setQLableText(testItem.test_name)

            # Create QListWidgetItem
            myQListWidgetItem = QListWidgetItem(self._widget.listWidget)
            # Set size hint
            myQListWidgetItem.setSizeHint(QSize(testItem._myQCustomQWidget.sizeHint().width(), 60))

            # Add QListWidgetItem into QListWidget
            self._widget.listWidget.addItem(myQListWidgetItem)
            self._widget.listWidget.setItemWidget(myQListWidgetItem, testItem._myQCustomQWidget)
            myQListWidgetItem.setIcon(QIcon(QPixmap(config.TEST_RESULT_DEFAULT_ICON_PATH)))

            # disable QlistWidgetItem
            if testItem.test_name == config.ATP_CONNECTIONS_TEST:
                myQListWidgetItem.setSelected(True)
                self._widget.listWidget.setCurrentItem(myQListWidgetItem)
                #self.current_test_item = myQListWidgetItem
                self.section_object = self.get_section_from_test_name(testItem.test_name)
                self.set_custom_normal_view()

            testResult = self.mGlobal.get_test_result(testItem.test_name, False)
            if testResult == config.TEST_RESULT_SUCCESS:
                myQListWidgetItem.setIcon(QIcon(QPixmap(config.TEST_RESULT_PASS_ICON_PATH)))
            elif testResult == config.TEST_RESULT_FAILED:
                myQListWidgetItem.setIcon(QIcon(QPixmap(config.TEST_RESULT_FAIL_ICON_PATH)))
            else:
                myQListWidgetItem.setIcon(QIcon(QPixmap(config.TEST_RESULT_DEFAULT_ICON_PATH)))

            section_obj = self.get_section_from_test_name(testItem.test_name)
            if testItem.test_name != config.ATP_CONNECTIONS_TEST:
                section_obj.update_state_signal.connect(self.section_state_callback)
            section_obj.draw_ui_signal.connect(self.draw_ui_callback)
            section_obj.show_instructions_signal.connect(self.show_instructions_callback)

        if config.TEST_MODE == config.TEST_MODE_FACTORY or config.TEST_MODE == config.TEST_MODE_DEBUG:
            pass
        else:
            self.validateRobotSN(self._widget.robotTextEdit.text())
            
        # record the time
        self.mGlobal.start_test_time = time.time()

    def mRobotNameButtonOnClick(self):
        robotName = self._widget.robotTextEdit.text()
        if robotName is not None or robotName != "":
            helpers.save_test_robot_name(robotName)
            #helpers.save_model_name()
        self.validateRobotSN(robotName)

    def sn_validation_finished(self, result, sn_number):
        if result == 0:
            if sn_number is not None or sn_number != "":
                helpers.save_test_robot_name(sn_number)
                #helpers.save_model_name()
            self.update_section_logs_section(config.STR_SN_GET_READY)
            self.mRobotSnAvailable = True
            self._widget.robotTextEdit.setText(sn_number)
            self._widget.SECTION_TESTING_button.setEnabled(True)
            self._widget.mRobotNameButton.setEnabled(False)
            self._widget.robotTextEdit.setEnabled(False)
            self.enableQlistWidgetItems(self._widget.listWidget)
            #self._widget.mRobotNameButton.setEnabled(True)
        else:
            self.update_section_logs_section(config.STR_ROBOT_STATUS.format("INVALID SN number"))
            self.mRobotSnAvailable = False
            self.disableQlistWidgetItems(self._widget.listWidget)
            self._widget.SECTION_TESTING_button.setEnabled(False)
        self.update_section_logs_section("====================")

    def head_card_sn_validation_finished(self, result, sn_number):
        if result == 0:
            self.update_section_logs_section(config.STR_SN_GET_READY) 
            self._widget.HeadTestBtn.setEnabled(True)
        else:
            self.update_section_logs_section(config.STR_ROBOT_STATUS.format("INVALID SN number"))
            self._widget.HeadTestBtn.setEnabled(False)
        self.update_section_logs_section("====================")

    def mb_sn_validation_finished(self, result, sn_number):
         if result == 0:
            self.update_section_logs_section(config.STR_SN_GET_READY) 
            self._widget.smt_testbtn.setEnabled(True)
         else:
            self.update_section_logs_section(config.STR_ROBOT_STATUS.format("INVALID SN number"))
            self._widget.smt_testbtn.setEnabled(False)
         self.update_section_logs_section("====================")

    

    def validateRobotSN(self, robotSN):
        # 00118370039
        if config.TEST_MODE_FORCE:
            if len(robotSN) == 11:
                self.update_section_logs_section("The current robot status: Serial verified, ready to continue!")
                #self.mRobotSnAvailable = True
                self._widget.robotTextEdit.setText(robotSN)
                self._widget.mRobotNameButton.setEnabled(False)
                self._widget.robotTextEdit.setEnabled(False)
                self.enableQlistWidgetItems(self._widget.listWidget)
                self._widget.SECTION_TESTING_button.setEnabled(True)
                #self._widget.mRobotNameButton.setEnabled(False)
                self._widget.HeadTestBtn.setEnabled(True)
                self._widget.smt_testbtn.setEnabled(True)

            return
        if config.TEST_MODE == config.TEST_MODE_FACTORY or config.TEST_MODE == config.TEST_MODE_UPGRADE:
            result = "INVALID SN number"
            if len(robotSN) == 11:
                self.update_section_logs_section("==========================")
                self.update_section_logs_section(config.SN_GET_INFO_FROM_SERVER)
                if self.validation_thread == None:
                    if config.TEST_MODE == config.TEST_MODE_UPGRADE:
                        self.validation_thread = FoxconnServiceQThread("sn_validation", robotSN, config.TEST_MODE_UPGRADE)
                    else:
                        self.validation_thread = FoxconnServiceQThread("sn_validation", robotSN)
                self.validation_thread.foxconn_service_finished_signal.connect(self.sn_validation_finished)
                self.validation_thread.start()
                self.mRobotSnAvailable = False
                self.disableQlistWidgetItems(self._widget.listWidget)
                self._widget.SECTION_TESTING_button.setEnabled(False)
            else:
                self.update_section_logs_section(config.STR_ROBOT_STATUS.format(result))
                self.mRobotSnAvailable = False
                self._widget.SECTION_TESTING_button.setEnabled(False)
                self.disableQlistWidgetItems(self._widget.listWidget)
                self._widget.mRobotNameButton.setEnabled(True)
        #Other Test Mode,just validate the sn total number is 11
        else:
            if len(robotSN) == 11:
                self.update_section_logs_section("The current robot status: Serial verified, ready to continue!")
                self._widget.robotTextEdit.setText(robotSN)
                self._widget.mRobotNameButton.setEnabled(False)
                self._widget.robotTextEdit.setEnabled(False)
                self.enableQlistWidgetItems(self._widget.listWidget)
                self._widget.SECTION_TESTING_button.setEnabled(True)
                #self._widget.HeadTestBtn.setEnabled(True)
                self._widget.smt_testbtn.setEnabled(True)

    def show_instructions_callback(self, test_name, operate_instructions):
        self._widget.section_new_details_text.setText(operate_instructions)

    def on_row_changed(self, index):
        self.list_widget_current_row=index
        print "QListWidget current row:{}".format(index)

    def on_row_Clicked(self, qListWidgetItem):
        if not self.mDoubleClicked:
            self.timer = QTimer()  # set up your QTimer
            self.timer.timeout.connect(self.itemSelectedTimeoutAction)  # connect it to your update function
            self.timer.start(300)  # set it to timeout in 300 ms
            #self.current_test_item = qListWidgetItem

    def on_row_doubleClick(self, qListWidgetItem):
        self.mDoubleClicked = True

    def itemSelectedTimeoutAction(self):
        self.timer.stop()
        #if self.mRobotSnAvailable == False:
        #    return
        if not self.mDoubleClicked:
            # do something, listitem has been clicked once
            #itemIndex = self._widget.listWidget.row(self.current_test_item)
            self._widget.SECTION_TESTING_button.setText('Start')
            self._widget.SECTION_TESTING_button.setStyleSheet("background-color: grey")
            print self.mTestItemsList[self.list_widget_current_row].test_name
            self.section_object = self.get_section_from_test_name(self.mTestItemsList[self.list_widget_current_row].test_name)

            # self.update_ui(self.mTestItemsList[itemIndex].test_name, config.SECTION_END)
            test_name = self.mTestItemsList[self.list_widget_current_row].test_name

            if test_name == config.LIDAR_SENSOR_NAME or test_name == config.GROUNDCAM_SENSOR_NAME \
                    or test_name == config.HEADCAM_SENSOR_NAME:
                self.set_custom_tf_view()
            elif test_name == config.ATP_HEAD_BUTTON_TEST:
                self.set_button_test_view()
            else:
                self.set_custom_normal_view()

            if test_name == config.APT_DOCK_CHARGER or test_name == config.ATP_BALANCE_TEST or test_name == config.ATP_WIRELESS_TEST \
                    or test_name == config.ATP_DOCK_STATION_RECOGNITION or test_name == config.ATP_HEAD_BUTTON_TEST or test_name == config.ATP_HEAD_LED_TEST \
                    or test_name == config.ATP_TABLET_CAMERAS_TEST or test_name == config.ATP_MB_FAN_TEST or test_name == config.ATP_VOLTAGE_POWER_TEST or test_name == config.ATP_HRGB_BASIC_TEST_METHOD_SUNNY or test_name == config.ATP_HRGB_BASIC_TEST_ORRBEC:
                self._widget.SECTION_TESTING_button.setEnabled(True)
            else:
                self._widget.SECTION_TESTING_button.setEnabled(self.mTestItemsList[self.list_widget_current_row].is_connected())

            # show user instruction
            userinfo = ""
            if test_name == config.ATP_CONNECTIONS_TEST:
                userinfo = config.CONNECTION_USER_INFO
            elif test_name == config.LIDAR_SENSOR_NAME:
                userinfo = config.LIDAR_USER_INFO
            elif test_name == config.ATP_HEAD_LED_TEST:
                userinfo = config.HEAD_LED_USER_INFO
            elif test_name == config.ATP_HEAD_BUTTON_TEST:
                userinfo = config.HEAD_BUTTON_USER_INFO
            elif test_name == config.ATP_DOCK_STATION_RECOGNITION:
                userinfo = config.DOCK_STATION_USER_INFO
            elif test_name == config.ATP_BOTTOM_RANGE_FINDERS:
                userinfo = config.BOTTOM_RANGE_FINDER_USER_INFO
            elif test_name == config.ATP_BACKTRAY_RANGE_FINDERS:
                userinfo = config.BACK_TRAY_RANGE_FINDER_USER_INFO
            # elif test_name == config.ATP_HRGB_BASIC_TEST:
            #     userinfo = config.HRGB_BASIC_TEST_USER_INFO
            elif test_name == config.ATP_TABLET_TESTS:
                userinfo = config.TABLET_TEST_USER_INFO
            elif test_name == config.ATP_SPEAKERS_TEST:
                userinfo = config.SPEAKERS_TEST_USER_INFO
            elif test_name == config.ATP_MICROPHONE_TEST:
                userinfo = config.MICROPHONE_TEST_USER_INFO
            elif test_name == config.APT_DOCK_CHARGER:
                userinfo = config.DOCK_CHARGER_USER_TEST_USER_INFO
            elif test_name == config.ATP_GCAM_BASIC_TEST:
                userinfo = config.GCAM_BASIC_TEST_USER_INFO
            elif test_name == config.GROUND_CAM_FLOOR_CALIBRATION:
                userinfo = config.GROUNDCAM_SENSOR_NAME_USER_INFO
            elif test_name == config.ATP_TILT_TEST:
                userinfo = config.TILT_USER_INFO
            elif test_name == config.ATP_HCAM_BASIC_TEST:
                userinfo = config.HCAM_BASIC_TEST_USER_INFO
            elif test_name == config.HEADCAM_SENSOR_NAME:
                userinfo = config.HEADCAM_SENSOR_NAME_USER_INFO
            elif test_name == config.ATP_ENCODERS_TEST:
                userinfo = config.ENCODERS_TEST_USER_INFO
            elif test_name == config.ATP_BALANCE_TEST:
                userinfo = config.BALANCE_TEST_USER_INFO
            elif test_name == config.ATP_WIRELESS_TEST:
                userinfo = config.ATP_WIRELESS_TEST_USER_INFO
            elif test_name == config.ATP_MB_IMU_TEST:
                userinfo = config.MB_IMU_TEST_USER_INFO
            elif test_name == config.ATP_MB_FAN_TEST:
                userinfo = config.MB_FAN_TEST_USER_INFO
            elif test_name == config.ATP_CLIFF_SNESOR_CALIBRATION:
                userinfo = config.MB_CLIFF_TEST_USER_INFO
            elif test_name == config.ATP_VOLTAGE_POWER_TEST:
                userinfo = config.MB_POWER_TEST_USER_INFO
            elif test_name == config.ATP_HRGB_BASIC_TEST_METHOD_SUNNY:
                 userinfo = config.ATP_HRGB_BASIC_TEST_METHOD_SUNNY
            elif test_name == config.ATP_HRGB_BASIC_TEST_ORRBEC:
                userinfo = config.ATP_HRGB_BASIC_TEST_ORRBEC
            self.show_user_instruction(userinfo)
        else:
            self.mDoubleClicked = False

    def set_custom_mic_view(self):
        self._widget.section_new_details_text.setVisible(True)
        self._widget.section_new_details_text.setText("")
        self._widget.section_old_details_text.setVisible(False)
        self._widget.label.setVisible(False)
        self._widget.label_2.setVisible(False)
        self._widget.widget_btn_test.setHidden(True)
        self._widget.SECTION_TESTING_button.setStyleSheet("background-color: grey")
        #self._widget.label_Mic_Arry.setHidden(False)
        #self._widget.label_Mic_Arry.setPixmap(QPixmap(os.path.join(config.ROOT_DIR, 'resource/mic_default.PNG')))

    def set_custom_normal_view(self):
        #self._widget.label_Mic_Arry.setHidden(True)
        self._widget.SECTION_TESTING_button.setStyleSheet("background-color: grey")
        self._widget.section_new_details_text.setVisible(True)
        self._widget.section_new_details_text.setText("")
        self._widget.section_old_details_text.setVisible(False)
        self._widget.label.setVisible(False)
        self._widget.label_2.setVisible(False)
        self._widget.widget_btn_test.setHidden(True)

    def set_custom_tf_view(self):
        #self._widget.label_Mic_Arry.setHidden(True)
        self._widget.SECTION_TESTING_button.setStyleSheet("background-color: grey")
        self._widget.section_new_details_text.setVisible(True)
        self._widget.section_new_details_text.setText("")
        self._widget.section_old_details_text.setVisible(True)
        self._widget.label.setVisible(True)
        self._widget.label_2.setVisible(True)
        self._widget.widget_btn_test.setHidden(True)

    def set_button_test_view(self):
        self.set_custom_normal_view()
        #self._widget.label_Mic_Arry.setHidden(False)
        self._widget.section_new_details_text.setVisible(False)
        self._widget.widget_btn_test.setHidden(False)

    def create_all_tests(self):
        self.mATPTilt = ATPTilt()
        # self.mATPLidarBasic = ATPLidarBasic()
        self.mATPBottomST = ATPBottomST()
        self.mATPBackST = ATPBackST()
        #self.mATPGCAM = ATPGCAM()
        self.mATPHCAM = ATPHCAM()

            
        if self.roboxHelper.getGroundTOFCameraType() == config.GROUND_ORBBEC_TOF_CAMERA_TYPE:
            self.mATPGCAM = ATP_ORBBEC_GRGB()
        else:
            self.mATPGCAM = ATPGCAM()

        self.mGroundcam_floor = GROUNDCAM_TF_FLOOR_SECTION()
        self.mATPEncoders = ATPEncoders()
        self.mATPSpeakers = ATPSpeakers()
        self.mATPMICArray = ATPMICArray()
        self.mLidarSection = LidarSection()
        #self.mGroundCamSection = GroundCamSection()
        self.mHeadCamTOFSection = HEADCAM_TF_SECTION()
        # self.mWireless = ATPWIRELESS()
        self.mBalance = ATPBALANCE()
        self.mDockCharger = ATPDOCKCHARGER()
        self.mMotherboardIMU = ATPMotherboardIMU()
        self.mDockStationDetect = ATPDOCKSTATION()
        self.mHeadled = ATPHEADLED()
        self.mHeadButton = ATPHEADBUTTON()
        self.mTablteTests=ATPTABLET_TESTS()
        #self.mGround_obstacle_test=GROUND_OBSTACLE_SECTION()
        self.mfan_test=ATPMBFAN()
        if config.TEST_MODE == config.TEST_MODE_HEAD:
            hardware_config=helpers.read_text_dictionary_file_into_dic2(config.HARDWARE_CONFIG_PATH)
            if hardware_config[config.HEAD_CARD_RGB_TEST_MODULE] == "1":
                self.mSMTTestSection = SMTTestSection(False, False,False,False,False,True,False,False,False,True,True)
            else:
                self.mSMTTestSection = SMTTestSection(False, False,False,False,False,True,False,False,False,False,True)
        #
        print "default lst_of_calib_sensors len:{}".format(len(SensorBase.lst_of_calib_sensors))
        for sensor_obj in SensorBase.lst_of_calib_sensors:
            sensor_obj.update_button_state_signal.connect(self.update_button_state)

    def get_section_from_test_name(self, test_name):
        if test_name == config.ATP_CONNECTIONS_TEST:
            return self.mATPConnections
        elif test_name == config.ATP_TILT_TEST:
            return self.mATPTilt
        elif test_name == config.ATP_BOTTOM_RANGE_FINDERS:
            return self.mATPBottomST
        elif test_name == config.ATP_BACKTRAY_RANGE_FINDERS:
            return self.mATPBackST
        elif test_name == config.ATP_GCAM_BASIC_TEST:
            return self.mATPGCAM
        elif test_name == config.ATP_HCAM_BASIC_TEST:
            return self.mATPHCAM
        elif test_name == config.ATP_HRGB_BASIC_TEST_ORRBEC:
            return self.hrgb_orbbec
        elif test_name == config.GROUND_CAM_FLOOR_CALIBRATION:
            return self.mGroundcam_floor
        elif test_name == config.ATP_ENCODERS_TEST:
            return self.mATPEncoders
        elif test_name == config.ATP_SPEAKERS_TEST:
            return self.mATPSpeakers
        elif test_name == config.ATP_MICROPHONE_TEST:
            return self.mATPMICArray
        elif test_name == config.LIDAR_SENSOR_NAME:
            return self.mLidarSection
        elif test_name == config.HEADCAM_SENSOR_NAME:
            return self.mHeadCamTOFSection
        elif test_name == config.ATP_BALANCE_TEST:
            return self.mBalance
        elif test_name == config.ATP_WIRELESS_TEST:
            return self.mWireless
        elif test_name == config.APT_DOCK_CHARGER:
            return self.mDockCharger
        elif test_name == config.ATP_MB_IMU_TEST:
            return self.mMotherboardIMU
        elif test_name == config.ATP_DOCK_STATION_RECOGNITION:
            return self.mDockStationDetect
        elif test_name == config.ATP_HEAD_BUTTON_TEST:
            return self.mHeadButton
        elif test_name == config.ATP_HEAD_LED_TEST:
            return self.mHeadled
        elif test_name == config.ATP_TABLET_TESTS:
            return self.mTablteTests
        elif test_name == config.GROUNDCAM_OBSTACLE_DETECT_TEST:
            return self.mGround_obstacle_test
        elif test_name == config.ATP_MB_FAN_TEST:
            return self.mfan_test
        elif test_name == config.ATP_CLIFF_SNESOR_CALIBRATION:
            return self.mcliff_sensor_cal
        elif test_name == config.ATP_VOLTAGE_POWER_TEST:
            return self.bpower
        elif test_name == config.ATP_HRGB_BASIC_TEST_METHOD_SUNNY:
            return self.hrgb_method_sunny
        else:
            return

    def section_state_callback(self, test_name, statusID, details):
        # print "Section state callback: {} {} {}".format(test_name, statusID, details)
        # print "section_state_callback"
        if statusID == config.SECTION_WAIT_USER_INPUT:
            # pop a dialog and wait for user input
            self.pop_dialog(test_name, details)
        elif statusID == config.SECTION_WAIT_USER_INPUT2:
            self.pop_inputDialog(test_name, details)
        else:
            self.update_section_logs_section(details)
            # if statusID == config.SECTION_END:
            #     if self.section_object.sensor_name in [config.HEADCAM_SENSOR_NAME, config.ATP_HCAM_BASIC_TEST]:
            #         self.roboxHelper.stop_head_tof_nodes()

            #     elif self.section_object.sensor_name in [config.GROUNDCAM_SENSOR_NAME, config.ATP_GCAM_BASIC_TEST]:
            #         self.roboxHelper.stop_ground_tof_nodes()

            self.update_ui(test_name, statusID)

    def draw_ui_callback(self, test_name, arg1, arg2):
        # print "Section state callback: {} {} {}".format(test_name, statusID, details)
        if test_name == config.ATP_MICROPHONE_TEST:
            # self.micIconIndex = index
            index = int(arg1)
            isPassed = arg2
            self._widget.label_Mic_Arry.setPixmap(
                QPixmap(os.path.join(config.ROOT_DIR, 'resource', '{}.PNG'.format(index))))
            curMIcPos = self.section_object.TEST_POS_NAME[index]
            nextMicPos = self.section_object.TEST_POS_NAME[self.section_object.globalState.mic_pos_index]
            if isPassed == "False":
                message = "Mic array position {} test :PASS\n please move to the next position: {}".format(curMIcPos,
                                                                                                           nextMicPos)
            else:
                message = "Mic array position {} test :FAIL\n you can test again at the same position within 60s {}".format(
                    curMIcPos, nextMicPos)
                self._widget.section_new_details_text.setText("")

    def update_ui(self, test_name, section_status):
        # print "section_status:{}".format(section_status)
        #print "sensor_name:{},test_name:{}".format(self.section_object.sensor_name,test_name)
        if self.section_object.sensor_name!=test_name and (config.TEST_MODE != config.TEST_MODE_MB and config.TEST_MODE !=config.TEST_MODE_HEAD):
            return
        if section_status == config.SECTION_TESTING or section_status == config.SECTION_CALIBRATING:
            # print 'SECTION_TESTING or SECTION_CALIBRATING'
            self._widget.SECTION_TESTING_button.setStyleSheet("background-color: yellow")
            self._widget.SECTION_TESTING_button.setText('Testing')
            self._widget.SECTION_TESTING_button.setEnabled(False)
            pass
        elif section_status == config.SECTION_END:
            self._widget.SECTION_TESTING_button.setEnabled(True)
            #print "{}".format(self.mSMTTestSection.finished_all_tests)
            if config.TEST_MODE == config.TEST_MODE_MB and self.mSMTTestSection.finished_all_tests:
                if self.mSMTTestSection.are_all_tests_ok():
                    self._widget.mb_test_result.setText(config.TEST_RESULT_SUCCESS)
                    self._widget.mb_test_result.setStyleSheet("color:green")
                    self._widget.SECTION_TESTING_button.setStyleSheet("background-color: green")
                    self._widget.SECTION_TESTING_button.setText(config.TEST_RESULT_SUCCESS)
                    self.mGlobal.mb_test_result=True

                    #auto update test result here
                    if not self.auto_upload_finished and len(self.mSMTTestSection.lst_of_all_tests)==len(config.MB_TEST_ITEMS):
                        #delay 3s
                        sleep(3)
                        self.mb_test_result_btn_click()
                        self.auto_upload_finished=True
                else:
                    self._widget.mb_test_result.setText(config.TEST_RESULT_FAILED)
                    self._widget.mb_test_result.setStyleSheet("color:red")
                    self._widget.SECTION_TESTING_button.setStyleSheet("background-color: red")
                    self._widget.SECTION_TESTING_button.setText(config.TEST_RESULT_FAILED)
                    #show update button
                    self._widget.mb_test_result_upload_btn.setHidden(False)

            elif config.TEST_MODE == config.TEST_MODE_HEAD and self.mSMTTestSection.finished_all_tests:
                if self.mSMTTestSection.are_all_tests_ok() and self.mHeadButton.are_all_tests_ok():
                    self._widget.head_test_result.setStyleSheet("color:green")
                    self._widget.head_test_result.setText(config.TEST_RESULT_SUCCESS)
                    self._widget.SECTION_TESTING_button.setStyleSheet("background-color: green")
                    self._widget.SECTION_TESTING_button.setText(config.TEST_RESULT_SUCCESS)
                    self.mGlobal.head_card_test_result=True

                    #auto update test result here
                    sleep(3)
                    if not self.auto_upload_finished:
                    	self.head_test_result_btn_click()
                    self.auto_upload_finished=True

                else:
                    self._widget.head_test_result.setText(config.TEST_RESULT_FAILED)
                    self._widget.head_test_result.setStyleSheet("color:red")
                    self._widget.SECTION_TESTING_button.setStyleSheet("background-color: red")
                    self._widget.SECTION_TESTING_button.setText(config.TEST_RESULT_FAILED)
                    #show update button
                    self._widget.head_test_result_upload_btn.setHidden(False)


            else:
                #print "test_name:{},current section:{}, test_result:{}".format(test_name,self.section_object.sensor_name,self.section_object.get_section_result())
                if self.section_object.get_section_result():
                    #print "current_test_item:{}".format(self.current_test_item)
                    self._widget.listWidget.currentItem().setIcon(QIcon(QPixmap(config.TEST_RESULT_PASS_ICON_PATH)))
                    self._widget.SECTION_TESTING_button.setStyleSheet("background-color: green")
                    self._widget.SECTION_TESTING_button.setText(config.TEST_RESULT_SUCCESS)
                
                    
                    if self.section_object.sensor_name in [config.LIDAR_SENSOR_NAME]:
                        self.update_section_logs_section("=====================")
                        self.update_section_logs_section("Saving the test status and new calib data.")
                        self.section_object.globalState.save_calib_data()
                        self.update_section_logs_section("Saved")

                    #move to next test item automatically
                    if test_name!=self.pre_test_name:
                        items_lens=self._widget.listWidget.count()
                        if self.list_widget_current_row<items_lens-1:
                            self.list_widget_current_row+=1
                        #print "list_widget_current_row:{},len:{}".format(self.list_widget_current_row,len(SensorBase.lst_of_calib_sensors))
                        self._widget.listWidget.setCurrentRow(self.list_widget_current_row)
                        sleep(3)
                        self.itemSelectedTimeoutAction()
                        
                        self.pre_test_name=test_name
                         
                        #start next test item automatically
                        if config.AUTO_TEST:
                            self._SECTION_TESTING_test()
                            
                     
                else:
                    if self.section_object.sensor_name == config.SMT_TEST:
                        self._widget.mb_test_result.setText(config.TEST_RESULT_FAILED)
                    self._widget.listWidget.currentItem().setIcon(QIcon(QPixmap(config.TEST_RESULT_FAIL_ICON_PATH)))
                    self._widget.SECTION_TESTING_button.setStyleSheet("background-color: red")
                    self._widget.SECTION_TESTING_button.setText(config.TEST_RESULT_FAILED)


                self.section_object.globalState.save_test_result()
        self.update_status_and_details_screen(section_status)

    def update_section_logs_section(self, s):
        self._widget.section_logs_text.appendPlainText(s)

    def update_status_and_details_screen(self, section_status):
        # update status and details section
        cur_sensor_name = self.section_object.sensor_name
        item_old_cali_data = self.section_object.globalState.get_calibration_data(cur_sensor_name, False)
        item_new_cali_data = self.section_object.globalState.get_calibration_data(cur_sensor_name, True)
        if item_old_cali_data:
            self._widget.section_old_details_text.setText(json.dumps(item_old_cali_data, indent=4))
        else:
            self._widget.section_old_details_text.setText("")
        if item_new_cali_data and section_status == config.SECTION_END:
            self._widget.section_new_details_text.setText(json.dumps(item_new_cali_data, indent=4))
        else:
            self._widget.section_new_details_text.setText("")

    def _SECTION_TESTING_test(self):
        self._widget.section_logs_text.setPlainText('')
        self.section_object.start()

    def pop_dialog(self, test_name, details):
        msg = QMessageBox()
        msg.setIcon(QMessageBox.Question)

        msg.setText(details)
        msg.setWindowTitle(test_name)
        msg.setStandardButtons(QMessageBox.Yes | QMessageBox.No)

        retval = msg.exec_()
        if retval == QMessageBox.Yes:
            self.section_object.reply_from_ui = True
        else:
            self.section_object.reply_from_ui = False

    def pop_upload_log_dialog(self, test_name, details):
        msg = QMessageBox()
        msg.setIcon(QMessageBox.Question)

        msg.setText(details)
        msg.setWindowTitle(test_name)
        msg.setStandardButtons(QMessageBox.Yes | QMessageBox.No)

        retval = msg.exec_()
        if retval == QMessageBox.Yes:
            # self.section_object.reply_from_ui = True
            self.uploadThread = FoxconnServiceQThread()
            self.uploadThread.foxconn_service_finished_signal.connect(self.on_upload_finished)
            self.uploadThread.start()
            pass
        else:
            # self.section_object.reply_from_ui = False
            pass

    def pop_inputDialog(self, test_name, details):
        if test_name == config.ATP_HEAD_LED_TEST:
            num, ok = QInputDialog.getInt(self._widget, "Color input Dialog",
                                          "please input the Color:red(1),green(2),blue(3)")
        elif test_name == config.ATP_SPEAKERS_TEST:
            num, ok = QInputDialog.getInt(self._widget, "Number input Dialog", "please input the number you hear")
        if ok:
            self.section_object.reply_from_ui = num
        else:
            self.section_object.reply_from_ui = 10

    def clear_logs_screen(self):
        self._widget.section_logs_text.setPlainText('')

    def kill_inmotion_sdk_progresses(self):
        os.system('echo {}|sudo -S pkill -9 inmotion_cmd_*'.format(config.SUDO_PASSWORD))

    def show_user_instruction(self, userinfo):
        self._widget.user_test_instruction_view.setText(userinfo)

    def initMenu(self):
        tools_menu = ToolsMenu(self)
        msgs_menu = MessagesMenu(self)
        fws_menu = FWsMenu(self)
        self.menuBar().addMenu(tools_menu)
        self.menuBar().addMenu(msgs_menu)
        self.menuBar().addMenu(fws_menu)
        