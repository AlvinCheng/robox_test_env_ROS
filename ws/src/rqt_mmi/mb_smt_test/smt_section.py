#!/usr/bin/env python

# 


from utils import config
from utils import helpers
from base.section_base import SectionBase
import mb_test
import roslaunch
from time import sleep
import os
import subprocess 
from python_qt_binding.QtCore import Signal
# what do we check here?

class SMTTestSection(SectionBase):
    update_mb_test_ui_state_signal = Signal(str, str)  # test item name, statusStr Passed failed
    def __init__(self,imu_test_isChecked,encoder_test_isChecked,st_test_isChecked,lidar_tes_isChecked,gcam_test_isChecked,hcam_rgb_orbbec_isChecked,tilt_test_isChecked,fan_test_isChecked,cliff_sensor_isChecked,mb_ddr_isChecked,usb_board_isChecked):
        super(SMTTestSection, self).__init__(config.SMT_TEST)
        self.imu_test_isChecked=imu_test_isChecked
        self.encoder_test_isChecked=encoder_test_isChecked
        self.st_test_isChecked=st_test_isChecked
        self.lidar_tes_isChecked=lidar_tes_isChecked
        self.gcam_test_isChecked=gcam_test_isChecked
        self.mb_ddr_isChecked=mb_ddr_isChecked
        self.tilt_test_isChecked=tilt_test_isChecked
        self.fan_test_isChecked=fan_test_isChecked
        self.cliff_sensor_isChecked=cliff_sensor_isChecked
        self.hcam_orbbec_rgb_isChecked=hcam_rgb_orbbec_isChecked
        self.usb_board_u_disk_isChecked = usb_board_isChecked


    def are_all_tests_ok(self):
        return self.test_result_smt

    def resetParams(self):
        mb_test.Mb_Test.lst_of_all_tests=[]
        self.lst_of_all_tests=[]
        self.section_status = config.SECTION_TESTING
        self.ground_tof_launch = None
        self.test_result_smt=True
        self.finished_all_tests=False


    def start_calibration(self):
        # over write
        
        self.start_test()

    def start_test(self):
        # over write
        # what do we check here
        self.resetParams()
        self.create_atp_tests()
        self.run_all_tests()
        self.print_results()
        self.end_test()

    def create_atp_tests(self):
        self.lst_of_all_tests=[]
        if self.imu_test_isChecked:
            self.imu_test = mb_test.Mb_Imu_Test(self,config.MB_TEST_NAME_IMU)
            self.lst_of_all_tests.append(self.imu_test)
        if self.encoder_test_isChecked:
            self.encoder_test = mb_test.Mb_Encoder_Test(self,config.MB_TEST_NAME_ENCODER)
            self.lst_of_all_tests.append(self.encoder_test)
        if self.st_test_isChecked:
            self.st_test = mb_test.Mb_ST_Test(self, config.MB_TEST_NAME_BOTTROM_ST)
            self.lst_of_all_tests.append(self.st_test)
        if self.lidar_tes_isChecked:
            self.lidar_test = mb_test.Mb_Lidar_Test(self, config.MB_TEST_NAME_LIDAR)
            self.lst_of_all_tests.append(self.lidar_test)
        if self.gcam_test_isChecked:
            if self.roboxHelper.getGroundTOFCameraType() == config.GROUND_ORBBEC_TOF_CAMERA_TYPE:
                self.gcam_test = mb_test.Mb_Orbbec_Camera_Test(self, config.MB_TEST_NAME_GROUND_ORBBEC_CAMERA)
            else:
                self.gcam_test = mb_test.Mb_Gcam_Test(self, config.MB_TEST_NAME_GCAM)
            self.lst_of_all_tests.append(self.gcam_test)
        if self.hcam_orbbec_rgb_isChecked:
            self.hcam_rgb_orbbec_test = mb_test.Mb_Orbbec_Camera_Test(self, config.MB_TEST_NAME_HEAD_ORBBEC_CAMERA)
            self.lst_of_all_tests.append(self.hcam_rgb_orbbec_test)
        if self.tilt_test_isChecked:
            self.tilt_test = mb_test.Mb_Tilt_Test(self, config.MB_TEST_NAME_TILT)
            self.lst_of_all_tests.append(self.tilt_test)
        if self.fan_test_isChecked:
            self.fan_test = mb_test.Mb_Fan_Test(self, config.MB_TEST_NAME_FAN)
            self.lst_of_all_tests.append(self.fan_test)
        if self.cliff_sensor_isChecked:
            self.cliff_test = mb_test.Mb_Cliff_Sensor_Test(self, config.MB_TEST_NAME_CLIFF)
            self.lst_of_all_tests.append(self.cliff_test)
        if self.mb_ddr_isChecked:
            self.mb_ddr_test = mb_test.Mb_DDR_Test(self, config.MB_DDR_TEST)
            self.lst_of_all_tests.append(self.mb_ddr_test)
        if self.usb_board_u_disk_isChecked:
            self.usb_board_test = mb_test.USB_BOARD_U_DISK_TEST(self,config.HEAD_CARD_USB_BOARD_U_DISK_TEST)
            self.lst_of_all_tests.append(self.usb_board_test)
        

    
    def run_all_tests(self):

        helpers.print_dashed_line()

        if config.TEST_MODE == config.TEST_MODE_HEAD:
            self.log_to_screen("\n\nStarting Head TOF and RGB Camera Tests:\n")
        else:
            self.log_to_screen("\n\nStarting Motherboard Tests:\n")
        
        for test in self.lst_of_all_tests:
            self.log_to_screen("   {} )  {}".format(test.test_id, test.test_name))

        for test in self.lst_of_all_tests:
            test.main_test()
        self.finished_all_tests=True
    

    def print_results(self):

        helpers.print_dashed_line()

        if config.TEST_MODE == config.TEST_MODE_HEAD:
            print("\nHead TOF and RGB Camera Test Results:\n")
            self.log_to_screen("\nHead TOF and RGB Camera Test Results:\n")
        else:
            print("\nMotherboard Test Results:\n")
            self.log_to_screen("\nMotherboard Test Results:\n")
        
        for test in self.lst_of_all_tests:
            if test.is_successful:
                print("\t{:<25} :  OK :)".format(test.test_name))
                self.log_to_screen("\t{:<25} :  OK :)".format(test.test_name))
                #self.test_result_smt=True
            else:
                print("\t{:<25} :  FAILED!".format(test.test_name))
                self.log_to_screen("\t{:<25} :  FAILED!".format(test.test_name))
                self.test_result_smt=False
                for error_info in test.errors_lst:
                    self.log_to_screen("\n{}".format(error_info))
        helpers.print_dashed_line()

    def update_mb_test_ui_state(self,test_name,result):
        self.update_mb_test_ui_state_signal.emit(test_name,result)

