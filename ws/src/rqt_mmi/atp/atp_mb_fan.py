#!/usr/bin/env python
from utils import config
from utils import helpers
from base.section_base import SectionBase
from generic_lib.msg import mbAdvanceStatus
from time import sleep
from utils.zmq_subscriber import zmqSubscriber
# what do we check here?

class ATPMBFAN(SectionBase):
    TEST_TIME_MAX=30
    def __init__(self):
        super(ATPMBFAN, self).__init__(config.ATP_MB_FAN_TEST) 


    def are_all_tests_ok(self):
        return self.result
    
    def resetParams(self):
        self.result=False
        self.fan_speed_percentage=0
        self.section_status = config.SECTION_TESTING

    def start_calibration(self):
        self.start_test()

    def start_test(self):
        self.resetParams()
        self.log_to_screen("start Fan test")
        self.mSenser_sub_mb=zmqSubscriber("/Motherboard/mbAdvanceStatus", mbAdvanceStatus, self.callback_mbAdvanceStatus)
        time_counter=0
        while True:
            sleep(1)
            #self.log_to_screen("fan_speed_percentage:{}".format(self.fan_speed_percentage))
            if self.fan_speed_percentage==0:
                print "fan test fail"
                break
            time_counter+=1
            self.log_to_screen("fan_speed_percentage:{},wait {}s".format(self.fan_speed_percentage,ATPMBFAN.TEST_TIME_MAX -time_counter))
            if time_counter==ATPMBFAN.TEST_TIME_MAX:
                self.log_to_screen("fan test ok!")
                self.result=True
                break
        self.mSenser_sub_mb.unregister()
        self.end_test()

    def callback_mbAdvanceStatus(self,msg):
        self.fan_speed_percentage=msg.fan_speed_percentage

