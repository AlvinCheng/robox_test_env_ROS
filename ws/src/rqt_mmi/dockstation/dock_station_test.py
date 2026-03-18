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


class Test_DockStationRecognition(TestClass):
    MAX_SCAM_RETRIES = 4
    MAX_RUN_TIME = 7
    NUM_OF_MSGS_TILL_RUNTIME_THRESH = 2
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
            self.sensor_obj.log_to_screen("lidar rpm 700 check failed")
            return

        self.scam_sub = zmqSubscriber(config.SCAM_TOPIC, LaserScan, self.scam_callback)
        print "\nReading Messages...Please Wait...\n"
        self.sensor_obj.log_to_screen("\nReading Messages...Please Wait...\n")

    def resetParams(self):
        self.test_result = False
        self.last_scam_msg = None
        self.scam_sub = None
        self.listener = None
        self.start_time = None
        self.scam_msg_lst = []
        self.scam_msg_dic_range_by_idx = {}
        self.scam_msg_dic_intensity_by_idx = {}
        self.scam_retries = 0
        self.avg_scan_results = {}
        self.avg_scam_results_idx = {}
        self.scan_msg_counter = 0
        self.scam_msg_counter = 0
        self.angle_increment = 0
        self.num_of_angles_per_scan = 0
        self.lidar_placement_offset_angle = 0
        self.run_time = 0
        self.section_status = config.SECTION_TESTING
        self.start_time = time.time()
        self.avg_scam_range_results_idx = {}
        self.avg_scam_intensity_results_idx = {}
        self.barcode_arr = []
        self.barcode_arr_index = 0
        self.is_successful = False
        self.group_dic = {}
        self.group_key_counter = 0
        self.error_list = []
        self.lock = threading.Lock()
        self.counter_scan_lidar_speed = 0
        self.lidar_feedback_speed_rpm = 0
        self.scam_msg_min_angle = 0


    def scam_callback(self, msg):
        with self.lock:
            self.last_scam_msg = msg
            if self.scam_retries == self.MAX_SCAM_RETRIES:
                self.MAX_RUN_TIME = 15
                config.NUM_OF_LIDAR_MSGS_TO_TEST_DOCKSTATION = 2

            self.check_exceeded_time()
            if self.num_of_angles_per_scan == 0:
                self.num_of_angles_per_scan = len(msg.ranges)
                self.scam_msg_min_angle = msg.angle_min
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

    def locate_recognition_dockstation(self):
        idx = self.angle_2_idx(config.DOCK_STATION_ANGLE)
        idx_lst = helpers.generate_idx_lst(idx, config.ANGLE_IDX_ERROR_THRESH_DOCK_STATION)
        idx_lst = [self.fix_index_boundary(i) for i in idx_lst]
        results_by_index = []
        results_intensity = []
        for angle_idx in idx_lst:
            avg_obj_range = self.avg_scam_range_results_idx[angle_idx]
            avg_obj_intensity = self.avg_scam_intensity_results_idx[angle_idx]
            test_angle = round(self.scam_msg_min_angle + angle_idx * self.angle_increment, config.DIGITS_TO_ROUND)
            print "test_angle:{}--avg_distance:{}----avg_intensity:{}".format(test_angle, avg_obj_range['avg'],
                                                                              avg_obj_intensity['avg'])
            if abs(config.DOCK_STATION_DISTANCE - avg_obj_range['avg']) < config.DOCK_STATION_DISTANCE_ERROR_THRESHOLD:
                results_by_index.append(angle_idx)
                results_intensity.append(avg_obj_intensity['avg'])

        print "results_by_index len:{}".format(len(results_by_index))
        print "number expected:{}".format(self.getNumofExpectedDockStation_scans())

        if len(results_by_index) >= 20:
            print "Found the DockStation"
            self.is_successful = True
        else:
            print "Can not Found the DockStation"
            self.error_list.append(self.DOCK_STATION_NOT_FOUND)
            self.is_successful = False
        
        if self.sensor_obj.lidar_type == config.LIDAR_TYPE_BLUESEA_50C:
            self.checkBarcodeIntensity(results_intensity)

    # check barcode intensity
    def checkBarcodeIntensity(self, intensity_list):
        strong_intensity_counter = 0
        for intensity_value in intensity_list:
            if intensity_value >= 150:
                strong_intensity_counter +=1
        
        if strong_intensity_counter <= 20:
            self.error_list.append(self.BARCODE_RECOGNITION_FAIL)
            self.is_successful = False
        print "checkBarcodeIntensity. strong_intensity_counter:{}".format(strong_intensity_counter)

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

    def angle_2_idx(self, angle):
        # self.angle_increment = config.CONST_2_PI_RAD / self.num_of_angles_per_scan
        idx = int((angle -self.scam_msg_min_angle)/ self.angle_increment)
        return idx

    def fix_index_boundary(self, angle_idx):
        if angle_idx < 0:
            angle_idx += self.num_of_angles_per_scan
        if angle_idx >= self.num_of_angles_per_scan:
            angle_idx -= self.num_of_angles_per_scan
        return angle_idx

    def analyze_messages(self):
        self.update_parameters_according_to_results()
        self.oraganize_msgs_data_into_dict()
        self.calc_range_avg_scam_results()
        self.calc_intensity_avg_scam_results()
        self.locate_recognition_dockstation()
        self.send_test_result_to_ui()
        sleep(2)
        self.sensor_obj.end_test()

    def getNumofExpectedDockStation_scans(self):
        self.each_scan_len = abs(config.DOCK_STATION_DISTANCE * math.tan(self.angle_increment))
        self.num_of_expected_dockstation_scans = int(
            config.DOCK_STATION_LENGHTH / self.each_scan_len) + 1  # hamsa law
        self.min_successful_indexes = int((self.num_of_expected_dockstation_scans * 0.7))  # 70 percent for now
        return self.min_successful_indexes

    def calc_range_avg_scam_results(self):
        for idx, values in self.scam_msg_dic_range_by_idx.items():
            with warnings.catch_warnings():
                warnings.simplefilter("ignore", category=RuntimeWarning)
                num_of_zeros = values.count(0.0)
                num_of_nans = sum(np.isnan(values))
                nonZeroValues = filter(lambda x: x != 0.0, values)
                avg_val = np.nanmean(nonZeroValues)
                std_val = np.nanstd(nonZeroValues)
                angle = helpers.normalize_angle(self.scam_msg_min_angle + self.angle_increment * idx)
                self.avg_scam_range_results_idx[idx] = {"avg": round(avg_val, config.DIGITS_TO_ROUND),
                                                        "std": round(std_val, config.DIGITS_TO_ROUND),
                                                        "num_of_zeros": num_of_zeros,
                                                        "num_of_nans": num_of_nans,
                                                        "num_of_msgs": len(values),
                                                        "angle": angle,
                                                        "idx": idx,
                                                        "ranges": values,
                                                        }

    def calc_intensity_avg_scam_results(self):
        for idx, values in self.scam_msg_dic_intensity_by_idx.items():
            with warnings.catch_warnings():
                warnings.simplefilter("ignore", category=RuntimeWarning)
                num_of_zeros = values.count(0.0)
                num_of_nans = sum(np.isnan(values))
                nonZeroValues = filter(lambda x: x != 0.0, values)
                avg_val = np.nanmean(nonZeroValues)
                std_val = np.nanstd(nonZeroValues)
                angle = helpers.normalize_angle(self.scam_msg_min_angle + self.angle_increment * idx)
                self.avg_scam_intensity_results_idx[idx] = {"avg": round(avg_val, config.DIGITS_TO_ROUND),
                                                            "std": round(std_val, config.DIGITS_TO_ROUND),
                                                            "num_of_zeros": num_of_zeros,
                                                            "num_of_nans": num_of_nans,
                                                            "num_of_msgs": len(values),
                                                            "angle": angle,
                                                            "idx": idx,
                                                            "intensities": values,
                                                            }

    def oraganize_msgs_data_into_dict(self):
        for msg in self.scam_msg_lst:
            """
            reverse list to overcome counter_clockwise
            publishing of ranges
            """
            for idx, range in enumerate(reversed(msg.ranges)):
                new_index = self.normalize_index_to_overcome_offsets(idx)

                if new_index not in self.scam_msg_dic_range_by_idx:
                    self.scam_msg_dic_range_by_idx[new_index] = []
                self.scam_msg_dic_range_by_idx[new_index].append(range)

            for idx, intensity in enumerate(reversed(msg.intensities)):
                new_index = self.normalize_index_to_overcome_offsets(idx)

                if new_index not in self.scam_msg_dic_intensity_by_idx:
                    self.scam_msg_dic_intensity_by_idx[new_index] = []
                self.scam_msg_dic_intensity_by_idx[new_index].append(intensity)

        # just for debuging,print the related data dict
        # print "scam_msg_dic_range_by_idx:{}".format(self.scam_msg_dic_range_by_idx)
        # print "scam_msg_dic_intensity_by_idx:{}".format(self.scam_msg_dic_intensity_by_idx)

    def update_parameters_according_to_results(self):
        self.angle_increment = config.CONST_2_PI_RAD / self.num_of_angles_per_scan
        if self.sensor_obj.lidar_type == config.LIDAR_TYPE_BLUESEA_50C:
             self.angle_increment = -self.angle_increment 
        self.idx_offset = int(-self.sensor_obj.globalState.new_tf_dic["base_laser_yaw"] / self.angle_increment)
        print "update_parameters_according_to_results idx_offset:{}".format(self.idx_offset)

    def normalize_index_to_overcome_offsets(self, idx):
        new_idx = idx + self.idx_offset
        if new_idx >= self.num_of_angles_per_scan:
            new_idx -= self.num_of_angles_per_scan

        if new_idx < 0:
            new_idx += self.num_of_angles_per_scan
        return new_idx
