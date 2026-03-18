#!/usr/bin/env python
from utils import config
from utils import helpers
from base.section_base import SectionBase
from generic_lib.msg import mbAdvanceStatus
from utils.zmq_subscriber import zmqSubscriber
from time import sleep
# what do we check here?

class ATPDOCKCHARGER(SectionBase):
    TIME_OUT_TEST=40
    def __init__(self):
        super(ATPDOCKCHARGER, self).__init__(config.APT_DOCK_CHARGER)


    def are_all_tests_ok(self):
        return self.test_result

    def resetParams(self):
        self.test_result=False
        self.mSenser_sub=None
        self.charging_state=2
        self.section_status = config.SECTION_TESTING

    def start_calibration(self):
        self.start_test()

    def start_test(self):
        self.resetParams()
        #restart motherboard_node
        self.roboxHelper.launch_motherboard_nodes()
        self.mSenser_sub=zmqSubscriber("/Motherboard/mbAdvanceStatus", mbAdvanceStatus, self.callback_mbAdvanceStatus)
        self.scanChargeStatement()  
        self.end_test()


    def scanChargeStatement(self):
        time_counter=ATPDOCKCHARGER.TIME_OUT_TEST
        while time_counter > 0:
            time_counter-=1
            sleep(1)  
            if self.charging_state==1:
                self.test_result=True
                self.log_to_screen("Charging Test OK")
                break
            else:
                self.log_to_screen("Charging Test({})......".format(time_counter))

        if time_counter==0:
            self.test_result=False
            self.log_to_screen("Charging Test Failed,Please make sure you have pluged in the dock station")
          
        self.mSenser_sub.unregister()

        

    def callback_mbAdvanceStatus(self, data):
        self.charging_state=data.charging

        

