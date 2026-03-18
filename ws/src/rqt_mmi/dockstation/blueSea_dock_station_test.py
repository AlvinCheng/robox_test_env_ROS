#!/usr/bin/env python
# --------------------------------------------------------------------------------------------
# TEST CLASSES
# --------------------------------------------------------------------------------------------
import math
import threading
import time
import warnings
from time import sleep

import numpy as np
from generic_lib.msg import mbAdvanceStatus
from sensor_msgs.msg import LaserScan

from base.test_objects import TestClass
from utils import config
from utils import helpers
from utils.zmq_subscriber import zmqSubscriber


class Test_FullBarcode_DockStationRecognition(TestClass):
    MAX_SCAM_RETRIES = 4
    MAX_RUN_TIME = 7
    NUM_OF_MSGS_TILL_RUNTIME_THRESH = 5
    DOCK_STATION_NOT_FOUND = "Dock station is not found"
    BARCODE_RECOGNITION_FAIL = "Barcode recognition fail"
    SCAN_LIDAR_SPEED_RETRIES = 10

    def __init__(self, sensor_obj, speed_percent,speed_rpm, test_name):
        TestClass.__init__(self, sensor_obj, test_name)
        self.resetParams()
        self.speed_percent=speed_percent
        self.speed_rpm = speed_rpm
        self.sensor_obj = sensor_obj
        self.test_name = test_name

    def start_test(self):

        self.resetParams()

        if not self.sensor_obj.roboxHelper.check_lidar_speed():
            self.sensor_obj.log_to_screen("lidar rpm check failed")
            return

        self.scam_sub = zmqSubscriber(config.SCAM_TOPIC, LaserScan, self.scam_callback)
        print "\nReading Messages...Please Wait...\n"
        self.sensor_obj.log_to_screen("\nReading Messages...Please Wait...\n")

    def resetParams(self):
        pass


    def scam_callback(self, msg):
        with self.lock:
            self.last_scam_msg = msg
            if self.scam_retries == self.MAX_SCAM_RETRIES:
                self.MAX_RUN_TIME = 15
                config.NUM_OF_LIDAR_MSGS_TO_TEST_DOCKSTATION = 5

            self.check_exceeded_time()
            if self.num_of_angles_per_scan == 0:
                self.num_of_angles_per_scan = len(msg.ranges)
                print "\nnum_of_angles per scan : {}\n".format(len(msg.ranges))
            # document only same frequency
            print "[{:<2} / {:<3}] - {}".format(self.scam_msg_counter, config.NUM_OF_LIDAR_MSGS_TO_TEST_DOCKSTATION,
                                                len(msg.ranges))
            if len(msg.ranges) != self.num_of_angles_per_scan:
                return
            if self.scam_msg_counter < config.NUM_OF_LIDAR_MSGS_TO_TEST_DOCKSTATION:
                self.scam_msg_lst.append(msg)
                self.scam_msg_counter += 1
            elif self.scam_sub is not None:
                self.sensor_obj.log_to_screen("Num of msgs exceeded, stop subscribing and start test")
                # stop subscribing
                self.scam_sub.unregister()
                self.scam_sub = None
                # start analyze
                self.analyze_messages()


    def check_exceeded_time(self):
        runtime = time.time() - self.start_time
        if (runtime > self.MAX_RUN_TIME and self.scam_msg_counter < self.NUM_OF_MSGS_TILL_RUNTIME_THRESH) or \
                runtime > self.MAX_RUN_TIME * 2 and self.scam_msg_counter < self.NUM_OF_MSGS_TILL_RUNTIME_THRESH * 2:
            if self.scam_msg_lst:
                self.num_of_angles_per_scan = len(self.last_scam_msg.ranges)
            else:
                return
            self.scam_msg_lst = []
            self.scam_msg_counter = 0
            self.start_time = time.time()
            print "\nRestarting Msg Data Base..."
            print "\nnum_of_angles per scan : {}".format(self.num_of_angles_per_scan)
            self.scam_retries += 1
            sleep(1)


    # check barcode intensity
    def checkBarcodeIntensity(self, intensity_list):
        self.is_successful = True


    def send_test_result_to_ui(self):
        if self.is_successful:
            result = "SUCCESS"
        else:
            result = "FAILED"
        s = "-" * 50 + """\n
        Test Name: {}
        Test Result:  {}
        """.format(self.test_name, result)
        self.sensor_obj.log_to_screen(s)
        if not self.is_successful:
            self.sensor_obj.log_to_screen("\nFailure Messeges:\n")
            for err in self.error_list:
                self.sensor_obj.log_to_screen(err)
                self.sensor_obj.log_to_screen("\n")

    def analyze_messages(self):
        pass







