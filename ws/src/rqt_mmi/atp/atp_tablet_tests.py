#!/usr/bin/env python
# PKG = "rqt_mmi"
# import roslib;roslib.load_manifest(PKG)
import rospy
from time import sleep
from utils import config
from utils import helpers
from base.section_base import SectionBase
import subprocess
import os
import time

class ATPTABLET_TESTS(SectionBase):
    MAX_TEST_TEMI =600
    def __init__(self):
        super(ATPTABLET_TESTS, self).__init__(config.ATP_TABLET_TESTS)
        #self.is_tablet_good=False


    def are_all_tests_ok(self):
        return self.is_tablet_good and self.adb_transfer_speed_test_ok

    def start_calibration(self):
        # over write
        self.start_test()

    def resetParams(self):
        self.process_adb_push =None
        self.is_tablet_good =False
        self.time_token=0
        self.adb_transfer_speed_test_ok =False
        self.section_status = config.SECTION_TESTING
 


    def start_test(self):
        self.resetParams()
        self.tablet_name=helpers.get_android_serial()
        self.adb_transfer_test_tmp_file_name =self.get_tmp_test_file_name()
        if self.adb_transfer_test_tmp_file_name:
            self.adb_transfer_test_tmp_file=os.path.join(config.ADB_TRANSFER_TEST_TMP_DIR, self.adb_transfer_test_tmp_file_name)
        else:
            raise Exception("test temp file is not exist")
        #command="adb -s {} shell pm clear com.roboteam.teamy.usa".format(self.tablet_name)
        #popen = subprocess.Popen(command, stdout=subprocess.PIPE,shell=True)

        #stop 
        #command="adb -s {} shell am force-stop {}".format(self.tablet_name,config.ANDROID_TOOLS_PACKAGE_NAME)
        #popen = subprocess.Popen(command, stdout=subprocess.PIPE,shell=True)
        #push a file, clear
        command="adb -s {} push {} {}".format(self.tablet_name,config.APP_TABLET_RESULT_PATH,"/sdcard/")
        push_result_process=subprocess.Popen(command, stdout=subprocess.PIPE, shell=True)
        while True:
            output = push_result_process.stdout.readline()
            self.log_to_screen(output)
            if output == '' and push_result_process.poll() is not None:
                break

        #delay 
        sleep(5)
        #open test ui
        command="adb -s {} shell am start -n com.roboteam.teamy.engineering/com.roboteam.teamy.engineering.MainActivity".format(self.tablet_name)
        popen = subprocess.Popen(command, stdout=subprocess.PIPE,shell=True)

        #adb speed test
        before_adb_test_time=time.time()
        self.start_adb_transfer_speed()
        self.scan_adb_transfer_speed()
        after_adb_test_time=time.time()
        self.time_token=after_adb_test_time-before_adb_test_time
        self.log_to_screen("adb transfering take {} s".format(self.time_token))
        adb_transfer_speed=self.cal_adb_transfer_speed_rate()
        self.log_to_screen("adb transfer speed rate: {} bytes/s".format(adb_transfer_speed))
        if adb_transfer_speed >=config.ADB_TRANSFER_SPEED_THRESHOLD:
            self.adb_transfer_speed_test_ok =True

        #when finish ,remove file
        command ="adb -s {} shell rm {}/{}".format(self.tablet_name,config.TABLET_DES_PATH,self.adb_transfer_test_tmp_file_name)
        content_text= helpers.get_answer_from_cmd(command)
        if content_text:
           self.log_to_screen("rm tmp file failed")
           self.end_test()
       
        #begin scan test result
        self.scanTabletTestResult()

        self.end_test()


    def scanTabletTestResult(self):
        #scan test result
        time_counter = ATPTABLET_TESTS.MAX_TEST_TEMI
        while time_counter > 0:
            time_counter-=1
            sleep(1)
            command = "adb -s {} shell cat {}".format(self.tablet_name,"/sdcard/android_tablet_test.txt")
            content_text= helpers.get_answer_from_cmd(command)
            print "content_text:{}".format(content_text)
            if "FAIL" in content_text:
                self.is_tablet_good = False
                self.log_to_screen("Tablet test failed!")
                break
            elif "PASS" in content_text:
                self.is_tablet_good = True
                self.log_to_screen("Tablet test successfully")
                break

            self.log_to_screen("Testing Time Counter remaining:{}(s)".format(time_counter))
        if time_counter==0:
            self.is_tablet_good = False
            self.log_to_screen("Time out for the tablet test,please retry")


    def start_adb_transfer_speed(self):
        command ="adb -s {} push -p {} {}".format(self.tablet_name,self.adb_transfer_test_tmp_file,config.TABLET_DES_PATH)
        self.process_adb_push = subprocess.Popen(command, stdout=subprocess.PIPE, shell=True)
            

    def scan_adb_transfer_speed(self):
        while True:
            output = self.process_adb_push.stdout.readline()
            self.log_to_screen(output)
            if output == '' and self.process_adb_push.poll() is not None:
                break
            self.log_to_screen(output)

    def cal_adb_transfer_speed_rate(self):
        size = os.path.getsize(self.adb_transfer_test_tmp_file)
        speed_rate=size/self.time_token
        return speed_rate

    def get_tmp_test_file_name(self):
        path_list=os.listdir(config.ADB_TRANSFER_TEST_TMP_DIR)
        print "path_list:{}".format(path_list)
        for filename in path_list:
            if os.path.splitext(filename)[1] == '.gz':
                self.log_to_screen("the tmp test file name: {}".format(filename))
                return filename
        return ""



