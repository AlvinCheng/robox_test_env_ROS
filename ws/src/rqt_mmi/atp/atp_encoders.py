#!/usr/bin/env python
#encoding: utf-8
from utils import config
from utils import helpers
from base.section_base import SectionBase
from generic_lib.msg import mbDebugStatus
from std_msgs.msg import Bool
from generic_lib.msg import mbAdvanceStatus
import os
from time import sleep
import threading
import subprocess
import numpy as np
from utils.zmq_publisher import zmqPublisher
from utils.zmq_subscriber import zmqSubscriber
from utils import robox_helpers
from sensor_msgs.msg import Imu

class ATPEncoders(SectionBase):

    FREEZE_COUNTER_THRESH = 1000
    MOTOR_ANGLE_DIFF_THRESH = 100
    MSG_NUM_TO_COLLECT = 10
    MSG_NUM_TO_COLLECT_HALL=100
    MSG_SKIP_NUM = 2
    MSG_NUM_TO_COLLECT_IMU=100
    IMU_ANGULAR_VELOCITY_Z_VALUE_ABNORMAL_NUM = 10
    IMU_ANGULAR_VELOCITY_Z_VALUE_THRESH = 0.7


    ERR_LEFT_FREEZE_COUNTER = "left freeze counter is too big"
    ERR_RIGHT_FREEZE_COUNTER = "right freeze counter is too big"
    ERR_MOTOR_ANGLE_DIFF = "angle difference between two motors is too big"
    ERRO_LEFT_HALL_COUNTER="[left_hall_counter] ,no change or the value is smaller than before"
    ERRO_RIGHT_HALL_COUNTER="[right_hall_counter],no change or the value is smaller than before"
    ERRO_MOTOR_REAL_SPEED_LEFT_HALL="left hall motor real speed is 0"
    ERRO_MOTOR_REAL_SPEED_RIGHT_HALL="right hall motor real speed is 0"
    ERRO_MOTORS_REAL_SPEED_HALL_DIFF_BIG = "[motor_real_speed_left_HALL ,motor_real_speed_right_HALL] diffrence is too big"
    ERRO_MOTORS_REAL_SPEED_LEFT_HALL_TOO_BIG = "motor_real_speed_left_HALL value is larger than 50"
    ERRO_MOTORS_REAL_SPEED_RIGHT_HALL_TOO_BIG = "motor_real_speed_right_HALL value is larger than 50"
    ERRO_IMU_ANGULAR_VELOCITY_Z_VALUE_TOO_BIG = "too many imu angular velocity z value larger than 0.7"
    ERROR_LEFT_CONTROL_STATE = "left control state value too many 1"
    ERROR_RIGHT_CONTROL_STATE = "right control state value too many 1"
    


    def __init__(self):    
        super(ATPEncoders, self).__init__(config.ATP_ENCODERS_TEST)

    def resetParams(self):
        self.section_status = config.SECTION_TESTING
        self.counter = 0
        self.msg_num_counter = 0
        #for hall counter
        self.counter_hall = 0
        self.msg_num_counter_hall = 0
        self.motor_angle_diff_ref = 0
        # true if left_motor_angle is bigger than right_motor_angle
        self.toggle_flag = True
        # whose angle is greater at the beginning of the calibration
        self.motor_with_angle_ahead = 0
        self.motor_with_angle_behind = 0

        self.msg_list = []
        self.left_freeze_counter_list = []
        self.right_freeze_counter_list = []
        self.left_motor_angle_list = []
        self.right_motor_angle_list = []
        self.error_list = []
        self.is_successful=False
        self.lock = threading.Lock()
        self.lock_hall = threading.Lock()
        self.left_hall_counter_list=[]
        self.right_hall_counter_list=[]
        self.msg_num_counter_hall=0
        self.msg_num_counter_imu=0
        self.left_hall_real_motor_speed_lst=[]
        self.right_hall_real_motor_speed_lst=[]
        self.msg_list_imu=[]
        self.imu_angular_z_value_abnormal_num=0
        self.left_control_state_list = []
        self.right_control_state_list = []


    def are_all_tests_ok(self):
        return self.is_successful


    def start_calibration(self):
        # over write
        self.start_test()

    # TODO: rewrite this part please... very hard to understand
    def encoder_mbDebugStatus_callback(self, msg):
        print "msg_num_counter:{} ".format(self.msg_num_counter)
        sleep(0.1)
        if self.msg_num_counter < self.MSG_NUM_TO_COLLECT:
            if self.counter < self.MSG_SKIP_NUM:
                self.counter += 1
            else:
                self.msg_list.append(msg)
                self.counter = 0
                self.msg_num_counter += 1
        else:
            self.encoder_sub.unregister()
            
        #self.msg_num_counter_hall+=1
        #print "msg_num_counter_hall:{}".format(self.msg_num_counter_hall)
        '''
        if self.msg_num_counter_hall <= self.MSG_NUM_TO_COLLECT_HALL:
            if not self.left_hall_counter_list:
                self.left_hall_counter_list.append(msg.left_hall_counter)
            elif self.left_hall_counter_list[-1] !=msg.left_hall_counter:
                self.left_hall_counter_list.append(msg.left_hall_counter)

            if not self.right_hall_counter_list:
                self.right_hall_counter_list.append(msg.right_hall_counter)  
            elif self.right_hall_counter_list[-1] !=msg.right_hall_counter:
                self.right_hall_counter_list.append(msg.right_hall_counter)
        else:
            self.encoder_sub.unregister()
            self.analyze_results_hall_counters()
        '''



    def analyze_results(self):

        for msg_num,msg in enumerate(self.msg_list):
            self.left_freeze_counter_list.append(msg.left_freeze_counter)
            self.right_freeze_counter_list.append(msg.right_freeze_counter)
            self.left_motor_angle_list.append(msg.left_motor_angle)
            self.right_motor_angle_list.append(msg.right_motor_angle)
            self.left_hall_real_motor_speed_lst.append(msg.motor_real_speed_left_HALL)
            self.right_hall_real_motor_speed_lst.append(msg.motor_real_speed_right_HALL)
            self.left_control_state_list.append(msg.left_control_state)
            self.right_control_state_list.append(msg.right_control_state)

            if not self.left_hall_counter_list:
                self.left_hall_counter_list.append(msg.left_hall_counter)
            elif self.left_hall_counter_list[-1] !=msg.left_hall_counter:
                self.left_hall_counter_list.append(msg.left_hall_counter)

            if not self.right_hall_counter_list:
                self.right_hall_counter_list.append(msg.right_hall_counter)  
            elif self.right_hall_counter_list[-1] !=msg.right_hall_counter:
                self.right_hall_counter_list.append(msg.right_hall_counter)

            print "left_hall_counter_list:{} right_hall_counter_list:{}".format(self.right_hall_counter_list,self.right_hall_counter_list)
            print "========================================================================"
            print "left control state:{} right_control_state:{}".format(self.left_control_state_list,self.right_control_state_list)
            

        if not all(left_state == 0 for left_state in self.left_control_state_list):
            print "left control state:{}".format(self.left_control_state_list)
            self.error_list.append(self.ERROR_LEFT_CONTROL_STATE)
        
        if not all(right_state == 0 for right_state in self.right_control_state_list):
            print "right control state:{}".format(self.right_control_state_list)
            self.error_list.append(self.ERROR_RIGHT_CONTROL_STATE)
            
        
        if max(self.left_freeze_counter_list) > self.FREEZE_COUNTER_THRESH:
            self.log_to_screen("left_freeze_counter exceeds {}\n".format(self.FREEZE_COUNTER_THRESH))
            self.error_list.append(self.ERR_LEFT_FREEZE_COUNTER)

        if max(self.right_freeze_counter_list) > self.FREEZE_COUNTER_THRESH:
            self.log_to_screen("right_freeze_counter exceeds {}\n".format(self.FREEZE_COUNTER_THRESH))
            self.error_list.append(self.ERR_RIGHT_FREEZE_COUNTER)

        self.log_to_screen("max left_hall_real_motor_speed {}\n".format(max(self.left_hall_real_motor_speed_lst)))
        self.log_to_screen("max right_hall_real_motor_speed {}\n".format(max(self.right_hall_real_motor_speed_lst)))
            
        if max(self.left_hall_real_motor_speed_lst) ==0:
            self.error_list.append(self.ERRO_MOTOR_REAL_SPEED_LEFT_HALL)

        if max(self.right_hall_real_motor_speed_lst) ==0: 
            self.error_list.append(self.ERRO_MOTOR_REAL_SPEED_RIGHT_HALL)

        if abs(max(self.left_hall_real_motor_speed_lst)-max(self.right_hall_real_motor_speed_lst))>100:
            self.error_list.append(self.ERRO_MOTORS_REAL_SPEED_HALL_DIFF_BIG)

        if max(self.left_hall_real_motor_speed_lst) >50:
            self.error_list.append(self.ERRO_MOTORS_REAL_SPEED_LEFT_HALL_TOO_BIG)
        if max(self.right_hall_real_motor_speed_lst) >50:
            self.error_list.append(self.ERRO_MOTORS_REAL_SPEED_RIGHT_HALL_TOO_BIG)

        # imu angluar z value 
        for z in range(len(self.msg_list_imu)):
            if abs(self.msg_list_imu[z]) > self.IMU_ANGULAR_VELOCITY_Z_VALUE_THRESH:
                self.imu_angular_z_value_abnormal_num+=1
                print "msg_list_imu z value:{}".format(self.msg_list_imu[z])
        if self.imu_angular_z_value_abnormal_num > self.IMU_ANGULAR_VELOCITY_Z_VALUE_ABNORMAL_NUM:
            self.error_list.append(self.ERRO_IMU_ANGULAR_VELOCITY_Z_VALUE_TOO_BIG)
            

        print "max motor_real_speed_left_HALL:{} max motor_real_speed_right_HALL:{}".format(max(self.left_hall_real_motor_speed_lst),max(self.right_hall_real_motor_speed_lst))
        print "max motor_real_speed_HALL diff:{}".format(abs(max(self.left_hall_real_motor_speed_lst)-max(self.right_hall_real_motor_speed_lst)))

        
        #self.analyze_results_hall_counters()

        for index in range(msg_num):

            # check the first entry in *_motor_angle_list, and mark the toggle_flag
            if not index:
                if self.left_motor_angle_list[index] >= self.right_motor_angle_list[index]:
                    self.toggle_flag = True
                else:
                    self.toggle_flag = False
                self.motor_angle_diff_ref = abs(self.left_motor_angle_list[index] - self.right_motor_angle_list[index])
                self.log_to_screen("toggle flag = {}\n".format(self.toggle_flag))
                self.log_to_screen("motor_angle_diff_ref = {}\n".format(self.motor_angle_diff_ref))
            
            if self.toggle_flag:
                self.motor_with_angle_ahead = self.left_motor_angle_list[index]
                self.motor_with_angle_behind = self.right_motor_angle_list[index]
            else:
                self.motor_with_angle_ahead = self.right_motor_angle_list[index]
                self.motor_with_angle_behind = self.left_motor_angle_list[index]
            
            self.log_to_screen("motor_with_angle_ahead = {}\n".format(self.motor_with_angle_ahead))
            self.log_to_screen("motor_with_angle_behind = {}\n".format(self.motor_with_angle_behind))
            self.log_to_screen("----------------------------------\n")
            angle_diff = abs(self.motor_with_angle_ahead - self.motor_with_angle_behind) - self.motor_angle_diff_ref

            # consider the situation where self.motor_with_angle_ahead rolls from +180 degree to -180 degree
            if self.motor_with_angle_ahead < self.motor_with_angle_behind:
                angle_diff = 360 - abs(self.motor_with_angle_ahead - self.motor_with_angle_behind) - self.motor_angle_diff_ref

            if angle_diff > self.MOTOR_ANGLE_DIFF_THRESH:
                self.log_to_screen("angle_diff exceeds {}\n".format(self.MOTOR_ANGLE_DIFF_THRESH))
                self.log_to_screen("angle_diff = {}\n".format(angle_diff))
                self.error_list.append(self.ERR_MOTOR_ANGLE_DIFF)
                
        if not self.error_list:
            self.log_to_screen(" ---- Success")
            self.is_successful = True
        else:
            self.is_successful = False
            self.log_to_screen(" ---- Failed")
            self.log_to_screen("\n")


    def print_calibration_result(self):

        helpers.print_dashed_line()

        print "\nEncoder Calibration Results:\n\n"
        if self.is_successful:
            print "   *** Encoder Calibrated Successfully :) *** \n\n"
        else:
            print "   *** Encoder Calibration Failed!!  ***\n\n      -  {}\n".format(self.error_list)
        
        helpers.print_dashed_line()

    def analyze_results_hall_counters(self):
        if len(self.left_hall_counter_list)==1:
            self.error_list.append(self.ERRO_LEFT_HALL_COUNTER)
            return

        if len(self.right_hall_counter_list)==1:
            self.error_list.append(self.ERRO_RIGHT_HALL_COUNTER)
            return

        for i,value in enumerate(self.left_hall_counter_list):
            self.log_to_screen("left_counter value:{}\n".format(value))
            if i<len(self.left_hall_counter_list)-1:
                if self.left_hall_counter_list[i+1]<self.left_hall_counter_list[i]:
                    self.error_list.append(self.ERRO_LEFT_HALL_COUNTER)
                    break

        for i ,value in enumerate(self.right_hall_counter_list):
            self.log_to_screen("right_counter value:{}\n".format(value))
            if i<len(self.right_hall_counter_list)-1:
                if self.right_hall_counter_list[i+1]<self.right_hall_counter_list[i]:
                    self.error_list.append(self.ERRO_RIGHT_HALL_COUNTER)
                    break
        
    def start_test(self):
        # over write start_test()
        #before test,public sys_command
        self.resetParams()

        question="please make sure you put the robot outside of the jig/n请确保已将机器人从夹具中拖出到空地"
        ans = self.pop_dialog_and_wait(question)
        if ans:
            self.log_to_screen("Start Encoder function check......")
        else:
            self.log_to_screen(question)
            return
        self.roboxHelper.pub_sys_command(config.SYSCOMMAND_ENABLE_MOTHERBOARD_DEBUG)
        sleep(5)
        self.log_to_screen("Encoders function test.\n")
        #self.calibration_pub = rospy.Publisher("/Motherboard/calibrate_mag_sensors",Bool,queue_size=5)
        self.calibration_pub = zmqPublisher(config.ENCODER_CALIBRATE_TOPIC,Bool)
        self.motor_off_pub = zmqPublisher("/Motherboard/motor_off",Bool)

        self.log_to_screen("--------------------------\n")
        self.log_to_screen(config.STR_ENCODER_HINT)
        self.log_to_screen("--------------------------\n")
        
        
        '''
        # check HDMI cable unplug event
        command = "xrandr |grep ' connected' |grep 'HDMI' |awk '{print $1}'"
        hdmi_status = helpers.get_answer_from_cmd(command)
        wait_count = 0
        while "HDMI" in hdmi_status:
            self.log_to_screen("HDMI still plugged, wait - {}".format(wait_count))
            sleep(3)
            hdmi_status = helpers.get_answer_from_cmd(command)
            wait_count += 1
        '''

        # start moving
        self.log_to_screen("start moving forward")
        self.motor_off_pub.publish(Bool(False))
        self.stSensor_rwa_sub = zmqSubscriber("/imu/data_raw",Imu,self.imu_data_raw_callback)
        sleep(1)
        self.calibration_pub.publish(Bool(False))
        sleep(1)
        self.encoder_sub = zmqSubscriber("/Motherboard/mbDebugStatus", mbDebugStatus, self.encoder_mbDebugStatus_callback)
        sleep(4)
        self.motor_off_pub.publish(Bool(True))
        sleep(1)
        self.motor_off_pub.publish(Bool(False))
        
        # sleep for a long time to prevent poping up a huge number of dialog boxes
        #stop moving

        #sleep(60)
        '''
        # wait user input
        question = """
        Does the robot move forward and backward automatically as expected?
        """

        ans = self.pop_dialog_and_wait(question)
        
        if ans and not self.error_list:
            self.log_to_screen(" ---- Success")
            self.is_successful = True
        else:
            self.is_successful = False
            self.log_to_screen(" ---- Failed")
        
        self.print_calibration_result()
        '''
        #waiting the message
        while self.msg_num_counter < self.MSG_NUM_TO_COLLECT:
            pass
        while self.msg_num_counter_imu < self.MSG_NUM_TO_COLLECT_IMU:
            pass

        self.analyze_results()

        sleep(2)
        self.print_calibration_result()
        # if os.path.exists(config.CHANGE_SCREEN_RESOLUTION_FILE_PATH):
        #     os.system('sh {}'.format(config.CHANGE_SCREEN_RESOLUTION_FILE_PATH))
        # else:
        #     self.update_section_logs_section("screen resolution setting script not exists...")
        self.end_test()

    def imu_data_raw_callback(self,msg):
        self.imu_raw_data_z_value=msg.angular_velocity.z
        sleep(0.1)
        if self.msg_num_counter_imu < self.MSG_NUM_TO_COLLECT_IMU:
            self.msg_list_imu.append(self.imu_raw_data_z_value)
            self.msg_num_counter_imu += 1
        else:
            self.stSensor_rwa_sub.unregister()
    