#!/usr/bin/env python
#encoding: utf-8

from utils import config
from base.section_base import SectionBase
from generic_lib.msg import ButtonEvent
from utils.zmq_subscriber import zmqSubscriber
'''
generic_lib/ButtonEvent
int32 EVENT_SINGLE_PRESS=0
int32 EVENT_DOUBLE_PRESS=1
int32 EVENT_LONG_PRESS=2
int32 EVENT_RELEASED=3
string button_name
int32 event
'''
class ATPHEADBUTTON(SectionBase):

    def __init__(self):
        super(ATPHEADBUTTON, self).__init__(config.ATP_HEAD_BUTTON_TEST)

    def start_calibration(self):
        # over write
        self.start_test()

    def start_test(self):
        self.resetParams()
        self.log_to_screen("Button testing\n")
        self.mButton_sub = zmqSubscriber(config.TOPIC_BUTTON_EVENT, ButtonEvent, self.button_event_callback)

    def resetParams(self):
        self.btn_main_is_ok=False
        self.btn_plus_is_ok=False
        self.btn_minus_is_ok=False
        self.section_status = config.SECTION_TESTING
    
    def button_event_callback(self,data):
    
        self.button_name=data.button_name
        print "button_event_callback:{}".format(data.button_name)
        self.update_button_color_signal.emit(self.button_name)
        if self.button_name==config.BUTTON_MAIN: 
            self.btn_main_is_ok=True
            
        elif self.button_name==config.BUTTON_PLUS:
            self.btn_plus_is_ok=True
            
        elif self.button_name==config.BUTTON_MINUS:
            
            self.btn_minus_is_ok=True

        if self.btn_main_is_ok and self.btn_minus_is_ok and self.btn_plus_is_ok:
            self.mButton_sub.unregister()
            self.log_to_screen("Buttons Test Successfully(按钮测试成功)\n")
            if config.TEST_MODE != config.TEST_MODE_HEAD:
                self.end_test()
        
            
            
    def are_all_tests_ok(self):
        return self.btn_main_is_ok and self.btn_minus_is_ok and self.btn_plus_is_ok 

    
