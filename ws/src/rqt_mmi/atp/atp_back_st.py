#!/usr/bin/env python
# encoding: utf-8
from utils import config
from time import sleep
import threading
from base.section_base import SectionBase
from generic_lib.msg import STRangeARR_MultiZone
from generic_lib.msg import stTofConfig
from utils.zmq_subscriber import zmqSubscriber
from utils.zmq_publisher import zmqPublisher
# what do we check here?

class ATPBackST(SectionBase):
    BACKST_EXPECTED_DISTANCE = 0.65
    BACKST_DIFF_THRESH = 0.15
    NUM_TEST=500
    NUM_FALSE = 25
    def __init__(self):
        super(ATPBackST, self).__init__(config.ATP_BACKTRAY_RANGE_FINDERS)

    def are_all_tests_ok(self):
        return self.is_success

    def start_calibration(self):
        self.start_test()

    def stSensor_callback(self, msg):
        print "test count :{}".format(self.stSensor_test_count)
        if self.lock.acquire():
            self.stSensor_test_count += 1
            if self.stSensor_test_count % 5 != 0:
                pass
            elif self.stSensor_test_count < self.NUM_TEST:
                sensor_num = 0
                for item in msg.sensor:
                    # each item have 4 range numbers
                    distance_num = 0
                    for distance in item.ranges:
                        if abs(distance/1000 - self.BACKST_EXPECTED_DISTANCE) > self.BACKST_DIFF_THRESH:
                            self.sensor_false_counters[sensor_num][distance_num] += 1
                            self.log_to_screen("{} - {} - {}\n".format(self.stSensor_test_count, item.id, item.ranges))
                        distance_num += 1
                    sensor_num += 1
            else:
                self.analyze_results()
                self.stSensor_sub.unregister()
                #self.stSensor_pub.unregister()
                self.end_test()
            self.lock.release()

    def formatRangesData(self,ranges):
        newRanges=[]
        for distance in ranges:
            distance=round(distance*1000,1)
            newRanges.append(distance)
        return newRanges
    


    def analyze_results(self):
        result = "==========False Counters==========\n"
        result += "{}\n".format(self.sensor_false_counters)
        
        for item in self.sensor_false_counters:
            self.lines_false_num=0
            for count in item:
                if count > self.NUM_FALSE:
                    self.lines_false_num+=1

                if self.lines_false_num>=2:
                    self.is_success = False
                    result += "=========Failed========"
                    self.log_to_screen(result)
                    return
        self.is_success = True
        result += "=========Success========"
        self.log_to_screen(result)
        

    def start_test(self):
        self.section_status = config.SECTION_TESTING
        self.pop_dialog_and_wait("please make sure you have remove the plastic cover on backtray\n请确保已经移除掉塑料保护膜")
        self.reset_param()
        self.log_to_screen("Back ST sensor testing\n")
        self.lock = threading.Lock()
        #self.setBackTraySTdataFormat()
        #self.stSensor_sub = rospy.Subscriber("/Tilt/tof", STRangeARR_MultiZone, self.stSensor_callback, queue_size=100)
        self.stSensor_sub = zmqSubscriber("/Tilt/tof", STRangeARR_MultiZone, self.stSensor_callback)


    def reset_param(self):
        self.is_success = None
        self.stSensor_test_count = 0
        self.lock=None
        self.stSensor_sub =None
        self.sensor_false_counters = [[0, 0, 0, 0], [0, 0, 0, 0], [0, 0, 0, 0]]
        #self.setBackTraySTdataFormat()

    def setBackTraySTdataFormat(self):
        self.stSensor_pub = zmqPublisher("/Tilt/tof_config",stTofConfig)
        msg = stTofConfig()
        msg.rows=2
        msg.columns=2
        msg.integration_msec=20
        self.stSensor_pub.publish(msg)
        
        

