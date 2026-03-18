#!/usr/bin/env python

from utils import config
from base.section_base import SectionBase
from generic_lib.msg import Color
from time import sleep

import random

class ATPHEADLED(SectionBase):
    def __init__(self):
        super(ATPHEADLED, self).__init__(config.ATP_HEAD_LED_TEST)

    def start_calibration(self):
        # over write
        self.start_test()

    def resetParams(self):
        self.white_test_issuccessful=None
        self.red_test_issuccessful=None
        self.green_test_issuccessful=None
        self.blue_test_issuccessful=None
        self.retValue=0
        self.colorindex=0
        self.color2=None
        self.section_status = config.SECTION_TESTING

    def color_test(self, color, name):
        self.roboxHelper.set_head_led_color(color)
        ans = self.pop_dialog_and_wait(name + "?")
        if ans:
            return True
        else:
            return False

    def start_test(self):
        self.resetParams()
            
        test_color = Color()

        test_color.R=255
        test_color.G=255
        test_color.B=255
        self.white_test_issuccessful = self.color_test(test_color, "White")
        self.log_to_screen("White - {}".format(self.white_test_issuccessful))

        test_color.R=255
        test_color.G=0
        test_color.B=0
        self.red_test_issuccessful = self.color_test(test_color, "Red")
        self.log_to_screen("Red - {}".format(self.red_test_issuccessful))

        test_color.R=0
        test_color.G=255
        test_color.B=0
        self.green_test_issuccessful = self.color_test(test_color, "Green")
        self.log_to_screen("Green - {}".format(self.green_test_issuccessful))

        test_color.R=0
        test_color.G=0
        test_color.B=255
        self.blue_test_issuccessful = self.color_test(test_color, "Blue")
        self.log_to_screen("Blue - {}".format(self.blue_test_issuccessful))
        
        self.end_test()


    def are_all_tests_ok(self):
        return self.white_test_issuccessful and self.red_test_issuccessful and self.green_test_issuccessful and self.blue_test_issuccessful
