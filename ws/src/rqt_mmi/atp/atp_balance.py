#!/usr/bin/env python
from utils import config
from utils import helpers
from base.section_base import SectionBase
# what do we check here?

class ATPBALANCE(SectionBase):

    def __init__(self):
        super(ATPBALANCE, self).__init__(config.ATP_BALANCE_TEST)
        
    def are_all_tests_ok(self):
        return self.result

    def resetParams(self):
        self.result=False

    def start_calibration(self):
        # over write
        self.start_test()

    def start_test(self):
        self.section_status = config.SECTION_TESTING
        ans_sim_card = self.pop_dialog_and_wait(config.STR_ROBOT_SIM_KAKA_TUO_CHECK)
        if ans_sim_card:
           self.ans_sim_card_result=True
        else:
           self.ans_sim_card_result=False

        # ans_balance = self.pop_dialog_and_wait(config.STR_ROBOT_BALANCE)
        # if ans_balance:
        #    self.ans_balance_result=False
        # else:
        #    self.ans_balance_result=True
        # print("{} === {}".format(self.ans_sim_card_result,self.ans_balance_result))
        #if self.ans_sim_card_result and self.ans_balance_result:
        
        if self.ans_sim_card_result:
            self.result = True
        else:
            self.result = False
 
        self.end_test()

