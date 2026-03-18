#!/usr/bin/env python
from utils import config
from utils import helpers
from time import sleep
import threading
import subprocess
import numpy as np
from base.section_base import SectionBase
from utils.zmq_subscriber import zmqSubscriber
from generic_lib.msg import Wakeup_word
from utils.zmq_publisher import zmqPublisher
# 
# 1 MICROPHONE_RIGHT_BACK
# 2 MICROPHONE_LEFT_BACK
# 3 MICROPHONE_LEFT_FRONT
# 4 MICROPHONE_RIGHT_FRONT
# 

class ATPMICArray(SectionBase):
    TEST_TIME_OUT =100
    MICS_FUNCTION_DIC={"1":False,"2":False,"3":False,"4":False}

    def trigger_word_wakeup_callback(self, msg):
        self.detect_wakeup =True

    def __init__(self):
        super(ATPMICArray, self).__init__(config.ATP_MICROPHONE_TEST)
        

    def resetParams(self):
        self.section_status = config.SECTION_TESTING
        ATPMICArray.MICS_FUNCTION_DIC = {key: False for key in ATPMICArray.MICS_FUNCTION_DIC}
        self.detect_wakeup =False


    def are_all_tests_ok(self):
        result=False
        if config.MIC_TEST_MODE_DINGDANG:
            result=self.detect_wakeup
        else:
            result = (False not in ATPMICArray.MICS_FUNCTION_DIC.values())
        return result

    def start_calibration(self):
        # over write
        self.start_test()

    def start_test(self):
        # over write
        # what do we check here
        self.resetParams()
        self.log_to_screen("Start mics Testing")
      
        

        if config.MIC_TEST_MODE_DINGDANG:
            #gain mic before test
            self.mic_gain_pub = zmqPublisher("/Head/Mic_Gain_cmd", UInt32)
            self.mic_gain_pub.publish(std_msgs.msg.UInt32(config.MIC_GAIN))
            self.roboxHelper.pub_sys_command("audio_assistant_response", "DingDang")
            sleep(1)
            # self.mic_sub=zmqSubscriber("trigger_word_wakeup", Wakeup_word, self.trigger_word_wakeup_callback)
            # while test_time < ATPMICArray.TEST_TIME_OUT:
            #     if self.detect_wakeup:
            #         self.log_to_screen("mic function is ok")
            #         self.mic_sub.unregister()
            #         break
            #     self.log_to_screen("time counter {}:".format(test_time))
            #     test_time+= 1
            #     sleep(1)
            # if test_time >= ATPMICArray.TEST_TIME_OUT:
            #     self.log_to_screen("mic test time out")
            #     self.mic_sub.unregister()
        else:
            self.roboxHelper.pub_sys_command("audio_assistant_response", "hi temi")

        for key in sorted(ATPMICArray.MICS_FUNCTION_DIC):
            self.test_mic(key)
            if not ATPMICArray.MICS_FUNCTION_DIC[key]:
                break
 
        self.end_test()


    def test_mic(self,mic_to_test):
        if mic_to_test=="1":
            self.log_to_screen(config.MICROPHONE_RIGHT_BACK)
        elif mic_to_test=="2":
            self.log_to_screen(config.MICROPHONE_LEFT_BACK)
        elif mic_to_test=="3":
            self.log_to_screen(config.MICROPHONE_LEFT_FRONT)
        elif mic_to_test=="4":
            self.log_to_screen(config.MICROPHONE_RIGHT_FRONT)

        self.roboxHelper.pub_sys_command("test_mic {}".format(mic_to_test),"")
        sleep(1)
        test_time =0
        self.mic_sub=zmqSubscriber("trigger_word_wakeup", Wakeup_word, self.trigger_word_wakeup_callback)
        while test_time < ATPMICArray.TEST_TIME_OUT:
            if self.detect_wakeup:
                self.log_to_screen("mic {} function is ok".format(mic_to_test))
                self.detect_wakeup =False
                ATPMICArray.MICS_FUNCTION_DIC[mic_to_test]=True
                self.mic_sub.unregister()
                break
            self.log_to_screen("testing {} time counter {}:".format(mic_to_test,test_time))
            test_time+= 1
            sleep(1)
        if test_time >= ATPMICArray.TEST_TIME_OUT:
            self.log_to_screen("mic {} test time out".format(mic_to_test))
            self.mic_sub.unregister()


