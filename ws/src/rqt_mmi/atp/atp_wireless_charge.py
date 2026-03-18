#!/usr/bin/env python
from time import sleep
from utils import config
from utils import helpers
from base.section_base import SectionBase
from generic_lib.msg import wirlessCharger
from time import sleep
from utils.zmq_subscriber import zmqSubscriber

# what do we check here?
class ATPWIRELESS(SectionBase):
    MAX_TIME_TEST=60
    SATTE_WIRELESS_CHARGE=9
    SATTE_WIRELESS_CHARGE_UNKNOWN=2
    def __init__(self):
        super(ATPWIRELESS, self).__init__(config.ATP_WIRELESS_TEST)

    def are_all_tests_ok(self):
        return self.test_result


    def start_calibration(self):
        self.start_test()

    def wirless_charge_callback(self,data):
        self.charge_state=data.state

    def resetParams(self):
        self.test_result=False
        self.section_status = config.SECTION_TESTING
        self.charge_state=ATPWIRELESS.SATTE_WIRELESS_CHARGE_UNKNOWN
    
    def check_wireless_charge_state(self):
        counter=ATPWIRELESS.MAX_TIME_TEST
        while counter>0:
            sleep(1)
            counter-=1
            if self.charge_state == ATPWIRELESS.SATTE_WIRELESS_CHARGE:
                self.test_result = True
                self.log_to_screen("Test SuccessFully!!!")
                break
            else:
                self.log_to_screen("WirelessCharge Testing:{}".format(counter))
        #failed
        if counter==0:
            self.log_to_screen("Test time out,please make sure you put the charging device on the back tray.")

        self.wirlesscharger_sub.unregister()

    def start_test(self):
        self.resetParams()
        ans = self.pop_dialog_and_wait(config.STR_WIRELESS_HINT)
        if ans:
            self.wirlesscharger_sub=zmqSubscriber(config.WIRLESSCHARGE_REPORT, wirlessCharger, self.wirless_charge_callback)
            self.log_to_screen("Start Testing.....")
            self.check_wireless_charge_state()
            self.log_to_screen("Finished Testing")
        sleep(1)
        self.end_test()

