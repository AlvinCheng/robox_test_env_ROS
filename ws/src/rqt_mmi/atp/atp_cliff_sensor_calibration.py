#!/usr/bin/env python
from utils import config
from utils import helpers
from base.section_base import SectionBase
from generic_lib.msg import mbAdvanceStatus
from time import sleep
from utils.zmq_subscriber import zmqSubscriber
from generic_lib.msg import nodeCommand
# what do we check here?
import string
class ATP_CLIFF_SENSOR_CALIBRATION(SectionBase):
    TEST_TIME_MAX=30
    def __init__(self):
        super(ATP_CLIFF_SENSOR_CALIBRATION, self).__init__(config.ATP_CLIFF_SNESOR_CALIBRATION) 


    def are_all_tests_ok(self):
        return self.result
    
    def resetParams(self):
        self.result=False
        self.section_status = config.SECTION_TESTING
        self.is_test_finished =False

    def start_calibration(self):
        self.start_test()

    def start_test(self):
        self.resetParams()
        self.log_to_screen("Cliff Sensor calibration start....")
        #do something
        self.syscommand_sub = zmqSubscriber("syscommand", nodeCommand, self.syscommand_callback)
        self.roboxHelper.pub_sys_command(config.SYSCOMMAND_CAL_CLIFF_SENSOR_COMMAND)

        time_counter=0
        while not self.is_test_finished:
            sleep(1)
            if self.result:
                print "Cliff sensor test successfully"
                break
            time_counter+=1
            if time_counter==ATP_CLIFF_SENSOR_CALIBRATION.TEST_TIME_MAX:
                self.log_to_screen("cliff sensor test time out ,please try again!")
                break

        self.end_test()

    def syscommand_callback(self,msg):
        if msg.command ==config.CAL_CLIFF_SUCCEED_CMD:
            self.result=True
            self.log_to_screen("Cliff sensor test successfully")
            self.log_to_screen(msg.subCommand)
            self.syscommand_sub.unregister()
        elif msg.command ==config.CAL_CLIFF_FAILED_CMD:
            self.is_test_finished =True
            self.result=False
            self.log_to_screen("Cliff sensor test failed")
            self.log_to_screen(msg.subCommand)
            self.syscommand_sub.unregister()

