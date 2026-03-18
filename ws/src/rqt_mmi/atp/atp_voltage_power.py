#!/usr/bin/env python
from utils import config
from utils import helpers
from base.section_base import SectionBase
# what do we check here?

class ATPVOLTAGEPOWER(SectionBase):

    def __init__(self):
        super(ATPVOLTAGEPOWER, self).__init__(config.ATP_VOLTAGE_POWER_TEST)
        
    def are_all_tests_ok(self):
        return self.result

    def resetParams(self):
        self.result=False

    def start_calibration(self):
        # over write
        self.start_test()

    def start_test(self):
      
        self.section_status = config.SECTION_TESTING
        self.log_to_screen("back 12V power test start!")
        ans = self.pop_dialog_and_wait(config.STR_ROBOT_VOLTAGE_POWER)
        if ans:
            ans_voltage=self.pop_dialog_and_wait(config.STR_ROBOT_VOLTAGE_POWER_CONFIRM)
            if ans_voltage:
                self.result=True
            else:
                self.result=False
        else:
           self.result=False
 
        self.end_test()

