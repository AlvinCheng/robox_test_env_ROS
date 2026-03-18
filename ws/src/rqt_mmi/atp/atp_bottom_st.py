#!/usr/bin/env python

from utils import config
from time import sleep
import threading
from base.section_base import SectionBase
from generic_lib.msg import STRangeARR_MultiZone
from generic_lib.msg import stTofConfig
from utils.zmq_subscriber import zmqSubscriber
from utils.zmq_publisher import zmqPublisher


class ATPBottomST(SectionBase):
    BOTTOM_ST_EXPECTED_DISTANCE = 0.32
    BOTTOM_ST_DIFF_THRESH = 0.07
    NUM_TEST=500
    NUM_FALSE = 25
    MAX_RETRY_NUM = 3
    CONFIG_TEST_MAX_TIME = 100
    def __init__(self):
        super(ATPBottomST, self).__init__(config.ATP_BOTTOM_RANGE_FINDERS)
        self.retry_num = 0

    def are_all_tests_ok(self):
        return self.is_success and self.config_changed

    def start_calibration(self):
        # over write
        self.start_test()

    def stSensor_callback(self, msg):
        self.stSensor_test_count +=1
        if self.stSensor_test_count %5 !=0:
            self.last_msg = msg
            return
        if self.stSensor_test_count < self.NUM_TEST:
            sensor_num = 0
            for i in range(3):
                item = msg.sensor[i]
                # each item have 4 range numbers
                for distance_num in range(4):
                    distance = item.ranges[distance_num]
                    if distance == -1:
                        distance = self.last_msg.sensor[i].ranges[distance_num]
                    distance=distance/1000.0
                    if abs(distance - self.BOTTOM_ST_EXPECTED_DISTANCE) > self.BOTTOM_ST_DIFF_THRESH:
                        self.sensor_false_counters[sensor_num][distance_num] += 1
                        self.log_to_screen("{} - {} - {}\n".format(self.stSensor_test_count, item.id, item.ranges))
                sensor_num += 1
            self.stSensor_test_count += 1
        #analyse sensor
        elif self.stSensor_test_count == self.NUM_TEST:
            self.analyze_results()
            if self.is_success:
                #continue to test if can change the tof_config
                self.log_to_screen("tof distance test succcessfully!!")
                self.config_test_mode = True
                self.setBottomSTdataFormat(1,1)
            elif self.retry_num < ATPBottomST.MAX_RETRY_NUM:
                # try again and only for once
                self.log_to_screen("tof distance test failed,retry.....")
                self.retry_num += 1
                self.resetParams()
            else:
                self.log_to_screen("tof distance test failed!!")
                self.stSensor_sub.unregister()
                self.end_test()

        #check config
        if self.config_test_mode:
            if len(msg.sensor[0].ranges) == 1:
                self.log_to_screen("config_changed test successfully")
                self.config_changed = True
                self.stSensor_sub.unregister()
                self.setBottomSTdataFormat(2,2)
                self.end_test()
            else:
                self.test_times+=1

            if self.test_times >=ATPBottomST.CONFIG_TEST_MAX_TIME:
                self.log_to_screen("config_changed test failed or timeout")
                self.stSensor_sub.unregister()
                self.setBottomSTdataFormat(2,2)
                self.end_test()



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
        self.resetParams()
        #self.roboxHelper.stop_ground_tof_nodes()
        self.stSensor_sub = zmqSubscriber("TOF_bottom/samples", STRangeARR_MultiZone, self.stSensor_callback)
        self.log_to_screen("Bottom ST sensor distance testing\n")
        
    
    def resetParams(self):  
        self.section_status = config.SECTION_TESTING
        self.stSensor_test_count = 0
        self.sensor_false_counters = [[0, 0, 0, 0], [0, 0, 0, 0], [0, 0, 0, 0]]
        self.is_success = None
        self.config_test_mode = False
        self.config_changed = False
        self.test_times =0
        
        
    def setBottomSTdataFormat(self,rows,columns):
        stSensor_pub = zmqPublisher("/TOF_bottom/tof_config",stTofConfig)
        sleep(1)
        msg = stTofConfig()
        msg.rows=rows
        msg.columns=columns
        msg.integration_msec=31
        stSensor_pub.publish(msg)
        sleep(1)
        stSensor_pub.stop_publishing()

    def end_test(self):
        super(ATPBottomST,self).end_test()
        #self.roboxHelper.launch_ground_tof_nodes()

        