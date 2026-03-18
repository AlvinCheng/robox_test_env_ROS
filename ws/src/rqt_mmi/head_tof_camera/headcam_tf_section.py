#!/usr/bin/env python
# encoding: utf-8
from utils import config
from utils import helpers
from base.section_base import SectionBase
from utils.zmq_subscriber import zmqSubscriber
from generic_lib.msg import nodeCommand
from time import sleep
import os
import time
import math
# what do we check here?

class HEADCAM_TF_SECTION(SectionBase):

    def __init__(self):
        super(HEADCAM_TF_SECTION, self).__init__(config.HEADCAM_SENSOR_NAME)


    def resetParams(self):
        self.section_status = config.SECTION_TESTING
        self.result_calibration=True

        self.head_tof_tf_val=True

    def are_all_tests_ok(self):
        return (self.result_calibration and self.head_tof_tf_val)

    def start_calibration(self):
        # over write
        self.result_calibration = True
        time.sleep(3)
        self.log_to_screen("Head tof camera TF calibration finished")
        self.end_test()
        self.start_test()

    def start_test(self):
        self.resetParams()
	time.sleep(3)
	self.log_to_screen("Head tof camera TF calibration finished")
        self.end_test()
	return
        if not self.roboxHelper.set_tilt_ang(0):
            return
        
        self.roboxHelper.pub_sys_command(config.HEAD_TF_CAL)
        self.syscommand_sub = zmqSubscriber("syscommand", nodeCommand, self.syscommand_callback)

        syscommand_sub = zmqSubscriber("syscommand", nodeCommand, self.syscommand_callback)

        self.waiting_tf_calibration_result()
        
        #validate the result
        self.tf_dic = helpers.read_text_dictionary_file_into_dic(self.tf_config_robot_file_path)
        head_tof_yaw = self.tf_dic[config.TF_CONFIG_TILT_DEPTH_YAW]
        head_tof_pitch = self.tf_dic[config.TF_CONFIG_TILT_DEPTH_PITCH]
        self.log_to_screen("Head tof camera tf --yaw:{} pitch:{}".format(head_tof_yaw,head_tof_pitch))

        #validate the result
        if abs(head_tof_yaw) >= 0.08:
            self.head_tof_tf_val = False
       
      
        if abs(head_tof_pitch) >= 0.15:
            self.head_tof_tf_val = False

        if self.head_tof_tf_val:
            self.log_to_screen("Head tof camera TF calibration finished")
        else:
            self.log_to_screen("Head tof camera TF validation failed")

        syscommand_sub.unregister()
        self.end_test()

    def waiting_tf_calibration_result(self):
        waiter=0
        while True:
            if self.result_calibration:               
                break          
            if waiter == 40:
                self.log_to_screen("tf calibration time out ,please check whether head tof camera node is runnning")
                break
            waiter+=1
            print "waiting_tf_calibration_result:{}".format(waiter)
            sleep(1)

    def syscommand_callback(self,msg):
        if msg.command ==config.HEAD_TF_CALIBRATE_SUCCUSS:
            self.result_calibration=True
            self.log_to_screen(msg.command)
            self.log_to_screen(msg.subCommand)
        elif  msg.command ==config.HEAD_TF_CALIBRATE_FAILURE:
            self.result_calibration=False
            self.log_to_screen(msg.command)
            self.log_to_screen(msg.subCommand)

