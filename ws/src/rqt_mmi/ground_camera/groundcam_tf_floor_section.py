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

class GROUNDCAM_TF_FLOOR_SECTION(SectionBase):

    def __init__(self):
        super(GROUNDCAM_TF_FLOOR_SECTION, self).__init__(config.GROUND_CAM_FLOOR_CALIBRATION)


    def resetParams(self):
        self.section_status = config.SECTION_TESTING
        self.result_calibration=False
        self.is_floor_calibration_done=False
        self.is_tf_calibration_done=False
        self.robox_time=time.strftime("%m-%d_%H-%M-%S", time.localtime()) 
        self.cal_val=0

        self.ground_tf_val=True

    def are_all_tests_ok(self):

        #return self.is_tf_calibration_done and self.is_floor_calibration_done
        return (self.result_calibration and self.ground_tf_val)

    def start_calibration(self):
        # over write
        self.start_test()

    def start_test(self):
        self.resetParams()
        question="are you ready for the ground calibration?\n请确定已经整理规整底部的防护布以及撕掉雷达顶盖保护膜"
        question="please put the robot to test jig?\n请把机器人推入测试夹具"
        ans = self.pop_dialog_and_wait(question)
        if ans:
            self.log_to_screen("Start Ground camera TF calibration......")
        else:
            self.log_to_screen("Try again once you are ready")
            return

        syscommand_sub = zmqSubscriber("syscommand", nodeCommand, self.syscommand_callback)

        #first ground tf calibration
        self.roboxHelper.pub_sys_command(config.GROUND_FORCE_TF_CAL)
        self.waiting_tf_calibration_result()

        #show result
        self.tf_dic = helpers.read_text_dictionary_file_into_dic(self.tf_config_robot_file_path)
        ground_roll = self.tf_dic[config.TF_CONFIG_BASE_GROUNDCAM_ROLL]
        ground_pitch = self.tf_dic[config.TF_CONFIG_BASE_GROUNDCAM_PITCH]
        ground_z = self.tf_dic[config.TF_CONFIG_BASE_GROUNDCAM_Z]
        self.log_to_screen("Ground camera tf--yaw:{} roll:{}".format(self.tf_dic[config.TF_CONFIG_BASE_GROUNDCAM_YAW],ground_roll))
        self.log_to_screen("Ground camera tf --pitch:{} z:{}".format(ground_pitch,ground_z) )

        #validate the result
        # if self.roboxHelper.getGroundTOFCameraType() == config.GROUND_INMOTION_TOF_CAMERA_TYPE:
        #     if abs(ground_roll-1.12) >= 0.1:
        #         self.ground_tf_val = False
        # else:
        #     if abs(ground_roll-1.9) >= 0.1:
        #         self.ground_tf_val = False
            
        # if abs(3.14 - ground_pitch) >=0.1 and abs(ground_pitch-0.0) >=0.1:
        #     self.ground_tf_val = False
      
        # if abs(ground_z - 0.28) >= 0.05:
        #     self.ground_tf_val = False

            
        if self.ground_tf_val:
            self.log_to_screen("Ground camera TF calibration finished")
        else:
            self.log_to_screen("Ground camera TF validation failed")
        

        #remove the ground floor calibration
        #self.log_to_screen("Ground camera result:tf->{}".format(self.is_tf_calibration_done))
        syscommand_sub.unregister()
        self.end_test()

        
        # #then ground floor calibration
        # self.log_to_screen("=====================")
        # if  self.is_tf_calibration_done:
        #     #check self_phase_val file
        #     if os.path.exists(config.GROUND_CAM_SELF_PHASE_FILE_PATH):
        #         self_phase_val=self.getGroundSelfPhaseVal()
        #         self.log_to_screen("Before floor calibration------>Self_Phase_val:{}".format(self_phase_val))
        #     duration_second=self.cal_duration_time()
        #     print "duration:{}".format(duration_second)

        #     self.log_to_screen("Start Ground camera Floor calibration......")
        #     #validate the self_val
        #     if os.path.exists(config.GROUND_CAM_SELF_PHASE_FILE_PATH):
        #         if self.validate_self_phase_val():
        #             self.ground_cal_floor()
        #         else:
        #             pass
      
        #     if not self.is_floor_calibration_done:
        #         #check the ground_camera_pub_node robox time
        #         if duration_second < 15*60:
        #             # user_hint="you have been waitting {} minutes for the floor calibration".format(duration_second/60)
        #             # self.log_to_screen(user_hint)
        #             user_hint="you still need to wait {} minutes for the floor calibration".format((15*60-duration_second)/60)
        #             self.log_to_screen(user_hint)
        #         else:
        #             if os.path.exists(config.GROUND_CAM_SELF_PHASE_FILE_PATH):
        #                 #update self_phase_val file
        #                 os.remove(config.GROUND_CAM_SELF_PHASE_FILE_PATH)
        #                 print "remove self_phase_val file"
        #                 if self.waiting_self_phase_val_file_generate():
        #                     self.ground_cal_floor()      
        #             else:
        #                 print "time out 15 minutes,self_phase_val file does not exist!"

        # # self.log_to_screen("Ground camera FLOOR calibration finished")
        # self.log_to_screen("Ground camera result:tf->{}, floor->{}".format(self.is_tf_calibration_done, self.is_floor_calibration_done)) 
        # self.end_test()

    def validate_self_phase_val(self):
        self.roboxHelper.pub_sys_command(config.GROUND_GET_CAL_VAL)
        return self.waitting_validate_val_result()
           


    def ground_cal_floor(self):
        self.roboxHelper.pub_sys_command(config.GROUND_START_CALIBRATE)
        self.waiting_floor_calibration_result()


    def waitting_validate_val_result(self):
        waiter=0
        sleep(1)
        #print "cal_val:{}".format(self.cal_val)
        self.log_to_screen("cal_val:{}".format(self.cal_val))
        while True:
            if self.cal_val <12 and self.cal_val>0:
                self.log_to_screen("validate value successfully")
                return True
            elif self.cal_val >=12:
                self.log_to_screen("validate value failed")
                return False
            if waiter==10:
                self.log_to_screen("get cal value time out ,please retry")
                return False
            waiter+=1



    def waiting_self_phase_val_file_generate(self):
        waiter=0
        #detect new file   
        while True:
            #print "I am detecting self_phase_val file value......"
            self.log_to_screen("I am detecting self_phase_val file value......")
            if os.path.exists(config.GROUND_CAM_SELF_PHASE_FILE_PATH):
                #print "find new file"
                self.log_to_screen("generated new file")
                return True
            if waiter==10:
                #print "time out for generating new self_phase_file"
                self.log_to_screen("time out for generating new self_phase_file")
                return False
            waiter+=1
            print waiter
            sleep(1)
        
    def cal_duration_time(self):
        duration_second=600
        ground_log_file_obj=self.roboxHelper.getLatestLogFile(config.GROUND_CAM_PUB_NODE_LOG_PATH)
        print('the latest file:{}'.format(ground_log_file_obj))
        if ground_log_file_obj:
            latest_ground_node_time=ground_log_file_obj.split(".")[0]
            print "latest_ground_node_time:{}".format(latest_ground_node_time)
            print "robox_time:{}".format(self.robox_time)
            time_node_lst=self.processDateStr(latest_ground_node_time)
            print "time_node_lst:{}".format(time_node_lst)
            time_robox_lst=self.processDateStr(self.robox_time)

            time_node_second=int(time_node_lst[0])*3600+int(time_node_lst[1])*60+int(time_node_lst[2])
            time_robox_second=int(time_robox_lst[0])*3600+int(time_robox_lst[1])*60+int(time_robox_lst[2])
            print "time_node_second:{} time_robox_second:{}".format(time_node_second,time_robox_second)
            
            duration_second=abs(time_node_second-time_robox_second)
            return duration_second

    def getGroundSelfPhaseVal(self):
        file_ob = open(config.GROUND_CAM_SELF_PHASE_FILE_PATH, 'r+')
        phase_value = file_ob.read()
        phase_value = phase_value.strip('\n')
        return phase_value


    def waiting_tf_calibration_result(self):
        waiter=0
        while True:
            if self.result_calibration:               
                break          
            if waiter==40:
                if not self.is_tf_calibration_done:
                    self.log_to_screen("tf calibration time out ,please check whether ground camera node is runnning")
                break
            waiter+=1
            print "waiting_tf_calibration_result:{}".format(waiter)
            sleep(1)


    def waiting_floor_calibration_result(self):
        waiter=0
        while True:
            if self.result_calibration==config.GROUND_CAMERA_FLOOR_CALIBRATION_RESULT:
                #after finished the calibration, read file again
                print "os.path.exists(config.GROUND_CAM_SELF_PHASE_FILE_PATH):{}".format(os.path.exists(config.GROUND_CAM_SELF_PHASE_FILE_PATH))
                if os.path.exists(config.GROUND_CAM_SELF_PHASE_FILE_PATH):
                    self_phase_val=self.getGroundSelfPhaseVal()
                    self.log_to_screen("After Floor calibration--------->self_phase_val:{}".format(self_phase_val))
                self.is_floor_calibration_done=True
                return

            if waiter==40:
                if not self.is_floor_calibration_done:
                    self.log_to_screen("floor calibration time out ,please retry")
                    if os.path.exists(config.GROUND_CAM_SELF_PHASE_FILE_PATH):
                        self_phase_val=self.getGroundSelfPhaseVal()
                        self.log_to_screen("Floor calibration time out--------->self_phase_val:{}".format(self_phase_val))
                    return
            waiter+=1
            print "waiting_floor_calibration_result:{}".format(waiter)
            sleep(1)

    def processDateStr(self,date_str):
        time_lst=[]
        date_filed_hour_minute_second=date_str.split("_")[1]

        hour=date_filed_hour_minute_second.split("-")[0]
        minutes=date_filed_hour_minute_second.split("-")[1]
        second=date_filed_hour_minute_second.split("-")[2]
        time_lst.append(hour)
        time_lst.append(minutes)
        time_lst.append(second)
        return time_lst

         
    def syscommand_callback(self,msg):
        if msg.command ==config.GROUND_TF_CALIBRATE_SUCCUSS:
            self.result_calibration=True
            self.log_to_screen(msg.command)
            self.log_to_screen(msg.subCommand)
        elif  msg.command ==config.GROUND_TF_CALIBRATE_FAILURE:
            self.result_calibration=False
            self.log_to_screen(msg.command)
            self.log_to_screen(msg.subCommand)

        if msg.command ==config.GROUND_SEND_CAL_VAL:
            self.cal_val=int(msg.subCommand)
            print "GROUND_SEND_CAL_VAL:{}".format(self.cal_val)

        #print "result_calibration:{}".format(self.result_calibration)

