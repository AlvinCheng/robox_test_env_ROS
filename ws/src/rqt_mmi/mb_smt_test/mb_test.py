#!/usr/bin/env python
import time
import os
import subprocess
from std_msgs.msg import Bool
from utils import config, helpers
from generic_lib.msg import IMU
from generic_lib.msg import mbDebugStatus
from geometry_msgs.msg import Twist
from sensor_msgs.msg import LaserScan
from sensor_msgs.msg import PointCloud2
from generic_lib.msg import tiltTo, tiltAdvanceStatus
from generic_lib.msg import STRangeARR_MultiZone
from time import sleep
from std_msgs.msg import Bool
from generic_lib.msg import mbAdvanceStatus
import threading
from utils.zmq_subscriber import zmqSubscriber
from utils.zmq_publisher import zmqPublisher
import string
import numpy as np
from sensor_msgs.msg import Imu
from generic_lib.msg import stTofConfig
from generic_lib.msg import nodeCommand
from generic_lib.msg import Wakeup_word
class Mb_Test(object):
    """
    parent class.
    implement run_test() in each test.
    """
    lst_of_all_tests = []
    PACKAGE_PATH = os.path.join(config.ROOT_DIR, 'mb_smt_test')
    LOG_DIR = os.path.join(PACKAGE_PATH, 'test_log')

    def __init__(self, sensor_obj, test_name):
        self.test_id = len(self.lst_of_all_tests) + 1
        self.test_name = test_name
        self.lst_of_all_tests.append(self)
        self.is_successful = False
        self.msg_num_counter = 0
        self.NUM_OF_MSG = 0
        self.msg_list = []
        self.errors_lst = []
        self.sensor_obj = sensor_obj

        # for test in self.lst_of_all_tests:
        #     print "test:-->{}".format(test.test_name)

    def main_test(self):
        self.print_start_test()
        self.run_test()
        self.analyze_results()
        self.print_test_results()
        self.print_parameters()
        self.print_errors_lst()

        self.send_test_result_to_mb_test_ui()

    def print_start_test(self):
        print "\n\n"
        helpers.print_dashed_line()
        print "Start Test  -  {} -  {}".format(self.test_id, self.test_name)
        self.sensor_obj.log_to_screen("\n\n Start Test  -  {} -  {}".format(self.test_id, self.test_name))
        helpers.print_dashed_line()

    def run_test(self):
        pass

    def analyze_results(self):
        pass

    def print_test_results(self):
        helpers.print_dashed_line()
        print "Test Number: {}".format(self.test_id)
        self.sensor_obj.log_to_screen("Test Number: {}".format(self.test_id))
        print "Test Name:   {}\n".format(self.test_name)
        self.sensor_obj.log_to_screen("Test Name:   {}\n".format(self.test_name))
        if self.is_successful:
            print "Test Result:  SUCCESS"
            self.sensor_obj.log_to_screen("Test Result:  SUCCESS")
        else:
            print "Test Result:  FAIL"
            self.sensor_obj.log_to_screen("Test Result:  FAIL")
        helpers.print_dashed_line()

    def print_parameters(self):
        pass

    def print_errors_lst(self):
        if self.errors_lst:
            print "Failure Messages:\n"
            self.sensor_obj.log_to_screen("Failure Messages:\n")
            for err in self.errors_lst:
                print " - {}".format(err)
                self.sensor_obj.log_to_screen(" - {}".format(err))
            helpers.print_dashed_line()

    def send_test_result_to_mb_test_ui(self):
        if self.is_successful:
            self.sensor_obj.update_mb_test_ui_state(self.test_name,config.TEST_RESULT_SUCCESS)
        else:
            self.sensor_obj.update_mb_test_ui_state(self.test_name,config.TEST_RESULT_FAILED)


class Mb_Imu_Test(Mb_Test):
    
    SCAN_IMU_RAW_DATA_TIMES=5
    def __init__(self, sensor_obj, test_name):
        super(Mb_Imu_Test, self).__init__(sensor_obj, test_name)
        
    def resetParams(self):
        self.counter_scan_imu_data=0
        self.sensor_result = False
        self.is_successful = True
        self.imu_raw_data_z_avg_value=0
        self.imu_raw_data_z_result=False
        self.counter_scan_imu_raw_data=0
        self.imu_raw_data_z_value=0
        self.imu_raw_data_y_value=0
        self.imu_raw_data_x_value=0
        self.imu_raw_data_angular_velocity_x=0
        self.imu_raw_data_angular_velocity_y=0
        self.imu_raw_data_angular_velocity_z=0
        self.imu_raw_data_angular_velocity_x_lst=[]
        self.imu_raw_data_angular_velocity_y_lst=[]
        self.imu_raw_data_angular_velocity_z_lst=[]
        self.imu_raw_data_linear_acceleration_x_lst=[]
        self.imu_raw_data_linear_acceleration_y_lst=[]
        self.imu_raw_data_linear_acceleration_z_lst=[]
        self.imu_raw_data_avg_angular_velocity_x=0
        self.imu_raw_data_avg_angular_velocity_y=0
        self.imu_raw_data_avg_angular_velocity_z=0
        self.imu_raw_data_validate_result=True


    def update_motherboard_imu_raw_data_callback(self,msg):
        self.imu_raw_data_x_value=msg.linear_acceleration.x
        self.imu_raw_data_y_value=msg.linear_acceleration.y
        self.imu_raw_data_z_value=msg.linear_acceleration.z
        self.imu_raw_data_angular_velocity_x=msg.angular_velocity.x
        self.imu_raw_data_angular_velocity_y=msg.angular_velocity.y
        self.imu_raw_data_angular_velocity_z=msg.angular_velocity.z
        


    def run_test(self):
        self.resetParams()
        self.stSensor_rwa_sub = zmqSubscriber("/imu/data_raw",Imu,self.update_motherboard_imu_raw_data_callback)
        self.analyze_messges_raw_data_imu()  
 

    def analyze_messges_raw_data_imu(self):
        while self.counter_scan_imu_raw_data<self.SCAN_IMU_RAW_DATA_TIMES:
            sleep(1)          
            print "counter_scan_imu_raw_data:{}".format(self.counter_scan_imu_raw_data)
            self.imu_raw_data_linear_acceleration_x_lst.append(self.imu_raw_data_x_value)
            self.imu_raw_data_linear_acceleration_y_lst.append(self.imu_raw_data_y_value)
            self.imu_raw_data_linear_acceleration_z_lst.append(self.imu_raw_data_z_value)
            self.imu_raw_data_angular_velocity_x_lst.append(self.imu_raw_data_angular_velocity_x)
            self.imu_raw_data_angular_velocity_y_lst.append(self.imu_raw_data_angular_velocity_y)
            self.imu_raw_data_angular_velocity_z_lst.append(self.imu_raw_data_angular_velocity_z)
            self.counter_scan_imu_raw_data+=1
        
        self.imu_raw_data_z_avg_value=np.nanmean(self.imu_raw_data_linear_acceleration_z_lst)
        self.sensor_obj.log_to_screen("avarage raw data of imu z value:{}".format(self.imu_raw_data_z_avg_value))

        self.imu_raw_data_y_avg_value=np.nanmean(self.imu_raw_data_linear_acceleration_y_lst)
        self.sensor_obj.log_to_screen("avarage raw data of imu y value:{}".format(self.imu_raw_data_y_avg_value))

        self.imu_raw_data_x_avg_value=np.nanmean(self.imu_raw_data_linear_acceleration_x_lst)
        self.sensor_obj.log_to_screen("avarage raw data of imu x value:{}".format(self.imu_raw_data_x_avg_value))



        self.imu_raw_data_avg_angular_velocity_x=np.nanmean(self.imu_raw_data_angular_velocity_x_lst)
        self.sensor_obj.log_to_screen("avarage raw data of imu angular_velocity_x value:{}".format(self.imu_raw_data_avg_angular_velocity_x))

        self.imu_raw_data_avg_angular_velocity_y=np.nanmean(self.imu_raw_data_angular_velocity_y_lst)
        self.sensor_obj.log_to_screen("avarage raw data of imu angular_velocity_y value:{}".format(self.imu_raw_data_avg_angular_velocity_y))

        self.imu_raw_data_avg_angular_velocity_z=np.nanmean(self.imu_raw_data_angular_velocity_z_lst)
        self.sensor_obj.log_to_screen("avarage raw data of imu angular_velocity_z value:{}".format(self.imu_raw_data_avg_angular_velocity_z))
        
        if abs(self.imu_raw_data_avg_angular_velocity_x)>=0.15:
            info_str="imu_raw_data_validate_result imu_raw_data_avg_angular_velocity_x :failed"
            self.is_successful = False
            return

        if abs(self.imu_raw_data_avg_angular_velocity_y)>=0.15:
            info_str="imu_raw_data_validate_result imu_raw_data_avg_angular_velocity_y :failed"
            self.is_successful = False
            return
        if abs(self.imu_raw_data_avg_angular_velocity_z)>=0.15:
            info_str="imu_raw_data_validate_result imu_raw_data_avg_angular_velocity_z :failed"
            self.is_successful = False
            return

        if abs(self.imu_raw_data_x_avg_value)>=0.1:
            info_str="imu_raw_data_validate_result imu_raw_data_linear_acceleration_x :failed"
            self.is_successful = False
            return
        if abs(self.imu_raw_data_y_avg_value)>=0.1:
            info_str="imu_raw_data_validate_result imu_raw_data_linear_acceleration_y :failed"
            self.is_successful = False
            return
        if abs(self.imu_raw_data_z_avg_value-9.8)>0.1:
            info_str="imu_raw_data_validate_result imu_raw_data_linear_acceleration_z:failed"
            self.is_successful = False
            return
        
        self.sensor_obj.log_to_screen(config.STR_IMU_RAW_DATA_VALIDATE_SUCCESS)
        self.stSensor_rwa_sub.unregister()

    




class Mb_Encoder_Test(Mb_Test):
    ERRO_LEFT_HALL_COUNTER="left hall counter value is wrong"
    ERRO_RIGHT_HALL_COUNTER="right hall counter value is wrong"
    MSG_NUM_TO_COLLECT_HALL=100
    ERR_ENCODER_MSG_NOT_RECEIVED = "no encoder messages received"
    ERR_LEFT_FREEZE_COUNTER = "left freeze counter is too big"
    ERR_RIGHT_FREEZE_COUNTER = "right freeze counter is too big"
    ERR_MOTOR_ANGLE_DIFF = "angle difference between two motors is too big"
    ERRO_MOTOR_REAL_SPEED_LEFT_HALL="left hall motor real speed is 0"
    ERRO_MOTOR_REAL_SPEED_RIGHT_HALL="right hall motor real speed is 0"
    ERRO_MOTORS_REAL_SPEED_HALL_DIFF_BIG = "[motor_real_speed_left_HALL ,motor_real_speed_right_HALL] diffrence is too big"
    ERRO_MOTORS_REAL_SPEED_LEFT_HALL_TOO_BIG = "motor_real_speed_left_HALL value is larger than 50"
    ERRO_MOTORS_REAL_SPEED_RIGHT_HALL_TOO_BIG = "motor_real_speed_right_HALL value is larger than 50"
    MOTOR_SPEED_LINEAR = 0.5
    MOTOR_SPEED_ANGULAR = 0
    PUB_LOOP_COUNTER_MAX = 25
    FREEZE_COUNTER_THRESH = 1000
    MOTOR_ANGLE_DIFF_THRESH = 300
    MAX_ERR_MSG_COUNT = 10
    NUM_OF_MSG = 100
    MSG_SKIP_NUM=2
    MSG_NUM_TO_COLLECT =10
    def __init__(self, sensor_obj, test_name):
        super(Mb_Encoder_Test, self).__init__(sensor_obj, test_name)
        self.reset_variables()


    def reset_variables(self):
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
        self.left_hall_real_motor_speed_lst=[]
        self.right_hall_real_motor_speed_lst=[]
        
    def encoder_callback(self, msg):
        #print "msg_num_counter:{} ".format(self.msg_num_counter)
        if self.msg_num_counter < self.MSG_NUM_TO_COLLECT:
            if self.counter < self.MSG_SKIP_NUM:
                self.counter += 1
            else:
                self.msg_list.append(msg)
                self.counter = 0
                self.msg_num_counter += 1
        else:
            self.encoder_sub.unregister()   
            '''
            self.msg_num_counter_hall+=1
            print "msg_num_counter_hall:{}".format(self.msg_num_counter_hall)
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
            self.lock.release()
            '''
                
    def analyze_results_hall_counters(self):
        if len(self.left_hall_counter_list)==1:
            self.error_list.append(self.ERRO_LEFT_HALL_COUNTER)
            return

        if len(self.right_hall_counter_list)==1:
            self.error_list.append(self.ERRO_RIGHT_HALL_COUNTER)
            return

        for i,value in enumerate(self.left_hall_counter_list):
            #self.sensor_obj.log_to_screen("left_counter value:{}\n".format(value))
            print("left_counter value:{}\n".format(value))
            if i<len(self.left_hall_counter_list)-1:
                if self.left_hall_counter_list[i+1]<self.left_hall_counter_list[i]:
                    self.error_list.append(self.ERRO_LEFT_HALL_COUNTER)
                    break

        for i ,value in enumerate(self.right_hall_counter_list):
            #self.sensor_obj.log_to_screen("right_counter value:{}\n".format(value))
            print("right_counter value:{}\n".format(value))
            if i<len(self.right_hall_counter_list)-1:
                if self.right_hall_counter_list[i+1]<self.right_hall_counter_list[i]:
                    self.error_list.append(self.ERRO_RIGHT_HALL_COUNTER)
                    break


    def run_test(self):
        self.reset_variables()
        #before test,public sys_command
        self.sensor_obj.roboxHelper.pub_sys_command(config.SYSCOMMAND_ENABLE_MOTHERBOARD_DEBUG)
        self.reset_variables()
        self.calibration_pub = zmqPublisher(config.ENCODER_CALIBRATE_TOPIC,Bool)
        self.motor_off_pub = zmqPublisher("/Motherboard/motor_off",Bool)
        #self.motor_off_pub.publish(Bool(False))
        sleep(1)
        self.calibration_pub.publish(Bool(False))
        sleep(1)
        self.encoder_sub = zmqSubscriber("/Motherboard/mbDebugStatus", mbDebugStatus, self.encoder_callback)
        sleep(4)
        #self.motor_off_pub.publish(Bool(True))
        #sleep(1)
        #self.motor_off_pub.publish(Bool(False))
        #close publiser
        #sleep(4)
        self.motor_off_pub.stop_publishing()
        self.calibration_pub.stop_publishing()

        #waiting the message
        while self.msg_num_counter < self.MSG_NUM_TO_COLLECT:
            pass

        self.analyze_results()


    def analyze_results(self):
        if not self.msg_list:
            self.errors_lst.append(self.ERR_ENCODER_MSG_NOT_RECEIVED)
            return

        for msg_num,msg in enumerate(self.msg_list):
            self.left_freeze_counter_list.append(msg.left_freeze_counter)
            self.right_freeze_counter_list.append(msg.right_freeze_counter)
            self.left_motor_angle_list.append(msg.left_motor_angle)
            self.right_motor_angle_list.append(msg.right_motor_angle)
            self.left_hall_real_motor_speed_lst.append(msg.motor_real_speed_left_HALL)
            self.right_hall_real_motor_speed_lst.append(msg.motor_real_speed_right_HALL)

            if not self.left_hall_counter_list:
                self.left_hall_counter_list.append(msg.left_hall_counter)
            elif self.left_hall_counter_list[-1] !=msg.left_hall_counter:
                self.left_hall_counter_list.append(msg.left_hall_counter)

            if not self.right_hall_counter_list:
                self.right_hall_counter_list.append(msg.right_hall_counter)  
            elif self.right_hall_counter_list[-1] !=msg.right_hall_counter:
                self.right_hall_counter_list.append(msg.right_hall_counter)

            print "left_hall_counter_list:{} right_hall_counter_list:{}".format(self.right_hall_counter_list,self.right_hall_counter_list)

        if max(self.left_freeze_counter_list) > self.FREEZE_COUNTER_THRESH:
            self.sensor_obj.log_to_screen("left_freeze_counter exceeds {}\n".format(self.FREEZE_COUNTER_THRESH))
            self.error_list.append(self.ERR_LEFT_FREEZE_COUNTER)

        if max(self.right_freeze_counter_list) > self.FREEZE_COUNTER_THRESH:
            self.sensor_obj.log_to_screen("right_freeze_counter exceeds {}\n".format(self.FREEZE_COUNTER_THRESH))
            self.error_list.append(self.ERR_RIGHT_FREEZE_COUNTER)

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

        print "max motor_real_speed_left_HALL:{} max motor_real_speed_right_HALL:{}".format(max(self.left_hall_real_motor_speed_lst),max(self.right_hall_real_motor_speed_lst))
        print "max motor_real_speed_HALL diff:{}".format(abs(max(self.left_hall_real_motor_speed_lst)-max(self.right_hall_real_motor_speed_lst)))

        for index in range(msg_num):
            # check the first entry in *_motor_angle_list, and mark the toggle_flag
            if not index:
                if self.left_motor_angle_list[index] >= self.right_motor_angle_list[index]:
                    self.toggle_flag = True
                else:
                    self.toggle_flag = False
                self.motor_angle_diff_ref = abs(self.left_motor_angle_list[index] - self.right_motor_angle_list[index])
                print("\n\ntoggle flag = {}\n".format(self.toggle_flag))
                print("motor_angle_diff_ref = {}\n".format(self.motor_angle_diff_ref))
            
            if self.toggle_flag:
                self.motor_with_angle_ahead = self.left_motor_angle_list[index]
                self.motor_with_angle_behind = self.right_motor_angle_list[index]
            else:
                self.motor_with_angle_ahead = self.right_motor_angle_list[index]
                self.motor_with_angle_behind = self.left_motor_angle_list[index]
            
            print("motor_with_angle_ahead = {}\n".format(self.motor_with_angle_ahead))
            print("motor_with_angle_behind = {}\n".format(self.motor_with_angle_behind))
            angle_diff = abs(self.motor_with_angle_ahead - self.motor_with_angle_behind) - self.motor_angle_diff_ref

            # consider the situation where self.motor_with_angle_ahead rolls from +180 degree to -180 degree
            if self.motor_with_angle_ahead < self.motor_with_angle_behind:
                angle_diff = 360 - abs(self.motor_with_angle_ahead - self.motor_with_angle_behind) - self.motor_angle_diff_ref

            if angle_diff > self.MOTOR_ANGLE_DIFF_THRESH:
                print("angle_diff exceeds {}\n".format(self.MOTOR_ANGLE_DIFF_THRESH))
                print("angle_diff = {}\n".format(angle_diff))
                self.error_list.append(self.ERR_MOTOR_ANGLE_DIFF)
        if not self.error_list:
            self.is_successful = True
        else:
            self.is_successful = False


class Mb_ST_Test(Mb_Test):

    def __init__(self, sensor_obj, test_name):
        super(Mb_ST_Test, self).__init__(sensor_obj, test_name)
        self.ERR_ST_MSG_NOT_RECEIVED = "no bottom st messages received"
        self.ERR_ST_CONFIG_SETTING_TEST_FAILED = "st setting test failed"
        self.NUM_OF_MSG = 50
        #self.stSensor_callback=None
        self.mb_st_sub=None
        self.config_changed=False
        self.config_test_mode=False
        self.test_times=0


    def stSensor_callback(self,msg):
        print "st_call_back"
        if self.msg_num_counter <= self.NUM_OF_MSG:
            self.msg_list.append(msg)
            self.msg_num_counter += 1
            print("received st message {}\n".format(self.msg_num_counter))
        else:
            self.config_test_mode = True
            self.setBottomSTdataFormat(1,1)
            #self.mb_st_sub.unregister()
        if self.config_test_mode == True:
            print "current_config:{}======".format(msg.sensor[0].ranges)
            if len(msg.sensor[0].ranges) == 1:
                self.sensor_obj.log_to_screen("config_changed test successfully")
                self.config_changed = True
                self.mb_st_sub.unregister()
                self.setBottomSTdataFormat(2,2)
                self.analyze_results()
            else:
                self.test_times+=1

            if self.test_times >=80:
                self.sensor_obj.log_to_screen("config_changed test failed or timeout")
                self.mb_st_sub.unregister()
                self.setBottomSTdataFormat(2,2)
                self.analyze_results()


    def run_test(self):
        self.mb_st_sub = zmqSubscriber("TOF_bottom/samples", STRangeARR_MultiZone, self.stSensor_callback)
        while True:
            time.sleep(1)
            if self.config_changed:
                break
            
            

    def analyze_results(self):
        print "self.config_changed:=========={}".format(self.config_changed)
        if not self.msg_list:
            self.errors_lst.append(self.ERR_ST_MSG_NOT_RECEIVED)
        if not self.config_changed:
            self.errors_lst.append(self.ERR_ST_CONFIG_SETTING_TEST_FAILED)
        if self.errors_lst:
            self.is_successful = False
        else:
            self.is_successful = True

    def setBottomSTdataFormat(self,rows,columns):
        stSensor_pub = zmqPublisher("/TOF_bottom/tof_config",stTofConfig)
        sleep(1)
        msg = stTofConfig()
        msg.rows=rows
        msg.columns=columns
        msg.integration_msec=30
        stSensor_pub.publish(msg)
        print "msg===={}".format(msg)
        sleep(1)
        stSensor_pub.stop_publishing()
        


class Mb_Lidar_Test(Mb_Test):
    ERROR_DATA_TOO_MANY_ERRORS = "Lidar datas Too many check sum errors"
    def __init__(self, sensor_obj, test_name):
        super(Mb_Lidar_Test, self).__init__(sensor_obj, test_name)
        self.SCAN_TXT_FILE = config.YDLIDAR_SCAN_FILE_PATH
        self.SCAN_TXT_FILE_KEYWORD = "error"
        self.ERR_SCAN_TXT_FILE = "ydlidar_scan.txt reports error"
        self.ERR_LIDAR_MSG_NOT_RECEIVED = "no lidar messages received"
        
        self.NUM_OF_MSG = 25
        self.MAX_NUM_OF_SCAN_ERROR = 5
        self.keyword_count = 0
        self.temp_str = ""
        self.scan_times_counter=0


    def lidar_callback(self,msg):
        if self.msg_num_counter <= self.NUM_OF_MSG:
            self.msg_list.append(msg)
            self.msg_num_counter += 1
            print("received lidar message {}\n".format(self.msg_num_counter))
        else:
            self.lidar_sub.unregister()

    def run_test(self):
        self.lidar_sub = zmqSubscriber(config.SCAM_TOPIC, LaserScan, self.lidar_callback)
        time.sleep(5)
        self.lidar_sub.unregister()


    def analyze_results(self):
        self.is_successful = True
        #record first error num
        self.start_errors_num=self.detect_Ydlidar_CheckSUM_Errors()
        while self.scan_times_counter<10:
            #self.detect_Errors_Ydlidar_Scan_File()
            #print "errors_counters:{}".format(self.errors_counter)
            current_check_sum_error_increased=int(self.detect_Ydlidar_CheckSUM_Errors())-int(self.start_errors_num)

            self.sensor_obj.log_to_screen("ydlidar data errors increased:{}".format(current_check_sum_error_increased))
            if current_check_sum_error_increased>=config.MIN_TOLERACE_CHECK_SUM_ERRORS:
                self.is_successful = False
                self.errors_lst.append(self.ERROR_DATA_TOO_MANY_ERRORS)
                return
            sleep(1)
            self.scan_times_counter+=1
        
        if not self.msg_list:
            self.errors_lst.append(self.ERR_LIDAR_MSG_NOT_RECEIVED)

        if self.errors_lst:
            self.is_successful = False
        else:
            self.is_successful = True

    def detect_Ydlidar_CheckSUM_Errors(self):
        command = 'grep "[LIDAR] Check SUM ERROR" ~/logs/ydlidar/ -nra | wc -l'
        check_sum_errors= helpers.get_answer_from_cmd(command)
        return check_sum_errors   


class Mb_Gcam_Test(Mb_Test):
    def __init__(self, sensor_obj, test_name):
        super(Mb_Gcam_Test, self).__init__(sensor_obj, test_name)
        self.ERR_GCAM_FRAME_NOT_RECEIVED = "no ground camera pointcloud received"  
        self.NUM_OF_MSG = 50

    def gcam_callback(self,msg):
        if self.msg_num_counter <= self.NUM_OF_MSG:
            self.msg_list.append(msg)
            self.msg_num_counter += 1
            print("received gcam message {}\n".format(self.msg_num_counter))
        else:
            self.gcam_sub.unregister()

    def run_test(self):
        self.gcam_sub = zmqSubscriber(config.GROUND_CAMERA_POINT_CLOUD_TOPIC, PointCloud2, self.gcam_callback)
        time.sleep(5)
        self.gcam_sub.unregister()

    def analyze_results(self): 
        if not self.msg_list:
            self.errors_lst.append(self.ERR_GCAM_FRAME_NOT_RECEIVED)

        if self.errors_lst:
            self.is_successful = False
        else:
            self.is_successful = True


class Mb_Orbbec_Camera_Test(Mb_Test):
    ERR_FRAME_NOT_RECEIVED = "no depth frame received"
    ERR_LOW_FRAME_RECEIVED = "low depth frame received"
    ERR_LOW_RGB_FPS = "low rgb fps" 
    AVG_RGB_FPS_MIN = 5
    MIN_DEPTH_FRAMES = 10
    
    def __init__(self, sensor_obj, test_name):
        super(Mb_Orbbec_Camera_Test, self).__init__(sensor_obj, test_name)
        self.NUM_OF_MSG = 50
        self.test_name = test_name
    
    def run_test(self):
        #1 means head camera 20 means test time (seconds)
        #5 means ground camera 20 means test time (seconds)
        if self.test_name == config.MB_TEST_NAME_HEAD_ORBBEC_CAMERA:
            self.sensor_obj.roboxHelper.stop_head_tof_nodes()
            sleep(2)
            command="{} {} {} {}".format(config.SDK_ORBBEC_NES_CAM_FILE_PATH,'h',1,1)
        elif self.test_name == config.MB_TEST_NAME_GROUND_ORBBEC_CAMERA:
            self.sensor_obj.roboxHelper.stop_ground_tof_nodes()
            # new image : get ground camera bus id
            #groundCameraBusID=self.sensor_obj.roboxHelper.getGroundCameraBusID()
            sleep(2)
            command="{} {} {} {}".format(config.SDK_ORBBEC_NES_CAM_FILE_PATH,'g',1,1)
        process = subprocess.Popen(command, shell=True, stdout=subprocess.PIPE)
        logs = ""
        depth_frame_counter  = 0
        avg_rgb_fps = 0
        fps_counter = 0
        sum_fps = 0
        #read result within 20s
        while True:
            output = process.stdout.readline()
            if fps_counter == 20:
                break
            elif config.NEW_DEPTH_GET_STREAM in output:
                depth_frame_counter += 1
            elif config.NEW_RGB_AVG_FPS in output:
                print output.strip()
                self.sensor_obj.log_to_screen("{}".format(output.strip()))
                tmp_fps = string.atof(output.strip().split("Camera rgb FPS:")[1])
                sum_fps += tmp_fps
                fps_counter += 1
        avg_rgb_fps = sum_fps / fps_counter
        print "avg_rgb_fps:{} depth_frame_counter:{}".format(avg_rgb_fps,depth_frame_counter)
        if self.test_name == config.MB_TEST_NAME_HEAD_ORBBEC_CAMERA:
            if avg_rgb_fps < 10:
                self.errors_lst.append(self.ERR_LOW_RGB_FPS)
        else:
            if avg_rgb_fps < Mb_Orbbec_Camera_Test.AVG_RGB_FPS_MIN:
                self.errors_lst.append(self.ERR_LOW_RGB_FPS)
                
        if depth_frame_counter < Mb_Orbbec_Camera_Test.MIN_DEPTH_FRAMES:
            self.errors_lst.append(self.ERR_LOW_FRAME_RECEIVED)
        self.sensor_obj.roboxHelper.stop_camer_driver_test_nodes()
        sleep(1)
        
    def analyze_results(self):
        if self.errors_lst:
            self.is_successful = False
        else:
            self.is_successful = True

class Mb_Hcam_Rgb_Test(Mb_Test):
    def __init__(self, sensor_obj, test_name):
        super(Mb_Hcam_Rgb_Test, self).__init__(sensor_obj, test_name)
        self.RGB_LOG_FILE_PATH = os.path.join(self.LOG_DIR, "rgb_log.log")
        self.HCAM_LOG_FILE_PATH = os.path.join(self.LOG_DIR, "hcam_log.log")
        self.HCAM_EMC_MODE = "1"
        self.ERR_RGB_FREEZE = "RGB camera freezes"
        self.ERR_RGB_BUSY = "RGB camera is in use"
        self.ERR_HCAM_FREEZE = "head tof freezes"
        self.ERR_HCAM_OPEN_FAIL = "head tof open fails"
        self.ERR_USB_SIGNAL ="usb signal failed too many times"
        self.ERR_LOW_FPS="fps too low"
        self.RGB_FREEZE_STR = "Unable to dequeue buffer"
        self.RGB_BUSY_STR = "Device or resource busy"
        self.HCAM_OPEN_FAIL_STR = "Open Uvc port failed"
        self.HCAM_LIB_NOT_FOUND = "error while loading shared libraries"
        self.ERR_RESOLUTION = "RGB resolution do not surport(720*480 or 800*600)"
        self.ERR_HCAM_NOT_EXIST="ERR_HCAM_NOT_EXIST"
        self.ERR_HCAM_FAIL_GET_FRAME="ERR_HCAM_FAIL_GET_FRAME"
        self.NUM_OF_MSG = 50
        self.TEST_TIME_DURATION = 30
        self.rgb_log_file_str = ""
        self.hcam_log_file_str = ""
        self.time_start = None
        self.time_elapsed = 0
        self.cmd = ""
        self.hcam_log_fd = None
        self.rgb_log_fd = None


    def kill_hcam_rgb(self):
        os.system("echo {} | sudo -S killall -9 guvcview".format(config.SUDO_PASSWORD))
        time.sleep(1)
        os.system("echo {} | sudo -S killall -9 {}".format(config.SUDO_PASSWORD,config.SDK_HEAD_CAM_EXAMPLE_FILE_NAME))
        time.sleep(1)

    def run_test(self):
        self.kill_hcam_rgb()
        self.sensor_obj.roboxHelper.stop_head_tof_nodes()
        # if  os.path.exists(self.HCAM_LOG_FILE_PATH):
        #     os.remove(self.HCAM_LOG_FILE_PATH)
        # self.cmd = "{} {} {} {}".format(config.SDK_HEAD_CAM_EXAMPLE_FILE_PATH, config.HCAM_DIS_CALIBRATION_PARAM, config.AUTO_TEST_MODE_HCAM_DIS_CALIBRATION, \
        #     self.HCAM_EMC_MODE)
        # self.hcam_log_fd = open(self.HCAM_LOG_FILE_PATH, 'w')
        # hcam_popen_obj = subprocess.Popen(self.cmd, shell=True, stdout=self.hcam_log_fd, stderr=self.hcam_log_fd)
        # self.hcam_log_fd.close()

        command="ls -l /dev/headcam_rgb"
        deviceinfo_str=helpers.get_answer_from_cmd(command)
        video_str=deviceinfo_str.split(" ")[-1].strip('\n')
        print "video_str:{}".format(video_str)

        command="cat /sys/class/video4linux/{}/device/../manufacturer".format(video_str)
        manufacturer = helpers.get_answer_from_cmd(command)
        if "MTD" in manufacturer:
            command="timeout 20 guvcview -w 3 -d /dev/headcam_rgb -f YUYV -x 720x480"
        else:
            command="timeout 20 guvcview -w 3 -d /dev/headcam_rgb -f YUYV -x 800x600"
        #self.rgb_log_fd = open(self.RGB_LOG_FILE_PATH, 'w')
        #rgb_popen_obj = subprocess.Popen("guvcview -w 3 -d /dev/headcam_rgb -f YUYV -x 720x480", shell=True, stdout=self.rgb_log_fd, stderr=self.rgb_log_fd)
        process = subprocess.Popen(command, shell=True, stdout=subprocess.PIPE)
        #self.rgb_log_fd.close()
        failed_counter = 0
        sleep(3)
        lst_fps_values=[]
        if config.TEST_MODE == config.TEST_MODE_HEAD:
            self.TEST_TIME_DURATION =config.HEAD_TEST_TIME_DURATION
        logs = ""
        while True:
            output = process.stdout.readline()
            if output == '' and process.poll() is not None:
                break
            if output:
                #print output.strip()
                logs = output.strip()
                if "Unable to dequeue" in logs:
                    failed_counter += 1
                if self.RGB_BUSY_STR in logs:
                    self.errors_lst.append(self.RGB_BUSY_STR)
                
                if self.RGB_FREEZE_STR in logs:
                    self.errors_lst.append(self.ERR_RGB_FREEZE)

                if "(fps)" in logs:
                    lst_str=logs.split()
                    ref_value=string.atof(lst_str[2].split(":")[1])
                    ts_value=string.atof(lst_str[3].split(":")[1])
                    frames_value=string.atof(lst_str[4].split(":")[1])
                    print "ref_value:{}".format(ref_value)
                    print "ts_value:{}".format(ts_value)
                    fps=1000000000*frames_value/(ts_value-ref_value)
                    print "fps={}".format(fps)
                    lst_fps_values.append(fps)

        #output the suport fps and video format
        command="uvcdynctrl -d /dev/{} -f".format(video_str)
        rgbCamraInfo=helpers.get_answer_from_cmd(command)
        

        
        print "usb signal failures {}".format(failed_counter)
        lst_fps_values.pop(0)
        print "lst_fps_values:{}".format(lst_fps_values)
        average_fps=np.nanmean(lst_fps_values)
        print "hrgb fps: {}".format(average_fps)

        if failed_counter > 6:
            self.is_hrgb_usb_signal_good = False
            self.errors_lst.append(self.ERR_USB_SIGNAL)
            #self.end_test()
            return
            

        #for MDT
        rgbCamraInfo= rgbCamraInfo.split("Pixel format: YUYV")[1]
        self.sensor_obj.log_to_screen("manufacturer:{} surport resolution for YUV {}".format(manufacturer,rgbCamraInfo))
        hrgb_value_threshhold=config.HRGB_FPS_VALUE_THRESHOLD_15
        if "MTD" in manufacturer:
            hrgb_value_threshhold=config.HRGB_FPS_VALUE_THRESHOLD_15
            if "720x480" in rgbCamraInfo:
                self.support_resolution =True
            else:
                self.sensor_obj.log_to_screen("do not support resolution 720*480")
                self.errors_lst.append(self.ERR_RESOLUTION)
                return

        else:
            hrgb_value_threshhold=config.HRGB_FPS_VALUE_THRESHOLD_15
            if "800x600" in rgbCamraInfo:
                self.support_resolution =True
            else:
                self.sensor_obj.log_to_screen("do not support resolution 800*600")
                self.errors_lst.append(self.ERR_RESOLUTION)
                return
        if average_fps<10:
                self.is_hrgb_fps_good = False
                self.sensor_obj.log_to_screen("the fps rate is too low")
                self.errors_lst.append(self.ERR_LOW_FPS)

        # #then check hcam log
        # self.hcam_log_file_str = open(self.HCAM_LOG_FILE_PATH, 'r').read()
        # if self.HCAM_OPEN_FAIL_STR in self.hcam_log_file_str:
        #     self.errors_lst.append(self.ERR_HCAM_OPEN_FAIL)

        # if self.HCAM_LIB_NOT_FOUND in self.hcam_log_file_str:
        #     self.errors_lst.append(self.ERR_HCAM_OPEN_FAIL)

        # #check head tof device if exists
        # device_is_exists=os.path.exists("/dev/headcam_depth")
        # if not device_is_exists:
        #     self.errors_lst.append(self.ERR_HCAM_NOT_EXIST)

        # #check head tof device if Get frame or open successfully
        # #"success -> Get scale" or"Open Cmd Port successed" or "Open Uvc port successed"
        # print "self.hcam_log_file_str:{}".format(self.hcam_log_file_str)
        # if "Open Uvc port successed" not in self.hcam_log_file_str:
        #     print "success-> Get scale not in self.hcam_log_file_str"
        #     self.errors_lst.append(self.ERR_HCAM_FAIL_GET_FRAME)
            
        # #check head tof device if open successfully by "check the firmware or hardware"
        # if "Please check the firmware or hardware"  in self.hcam_log_file_str:
        #     self.errors_lst.append(self.ERR_HCAM_FAIL_GET_FRAME)
        
        #hcam_popen_obj.terminate()
        #rgb_popen_obj.terminate()
        self.kill_hcam_rgb()
 
    def analyze_results(self):
        if self.errors_lst:
            self.is_successful = False
        else:
            self.is_successful = True

class Mb_Tilt_Test(Mb_Test):
    def __init__(self, sensor_obj, test_name):
        super(Mb_Tilt_Test, self).__init__(sensor_obj, test_name)
        self.ERR_TILT_FW_MSG_NOT_RECEIVED = "no tilt fw message received"
        self.ERR_TILT_ST_MSG_NOT_RECEIVED = "no tilt st message received" 
        self.NUM_OF_MSG = 15
        self.fw_msg_num_counter = 0
        self.st_msg_num_counter = 0
        self.fw_msg_list = []
        self.st_msg_list = []

    def tilt_fw_callback(self,msg):
        if self.fw_msg_num_counter <= self.NUM_OF_MSG:
            self.fw_msg_list.append(msg)
            self.fw_msg_num_counter += 1
            print("received tilt fw message {}\n".format(self.fw_msg_num_counter))
        else:
            self.tilt_fw_sub.unregister()

    def tilt_st_callback(self,msg):

        if self.st_msg_num_counter <= self.NUM_OF_MSG:
            self.st_msg_list.append(msg)
            self.st_msg_num_counter += 1
            print("received tilt st message {}\n".format(self.st_msg_num_counter))
        else:
            self.tilt_st_sub.unregister()

    def run_test(self):
        self.tilt_fw_sub = zmqSubscriber("/Tilt/advance_status", tiltAdvanceStatus, self.tilt_fw_callback)
        self.tilt_st_sub = zmqSubscriber("/Tilt/tof", STRangeARR_MultiZone, self.tilt_st_callback)
        time.sleep(5)
        self.tilt_fw_sub.unregister()
        self.tilt_st_sub.unregister()

    def analyze_results(self):
        if not self.fw_msg_list:
            self.errors_lst.append(self.ERR_TILT_FW_MSG_NOT_RECEIVED)
        if not self.st_msg_list:
            self.errors_lst.append(self.ERR_TILT_ST_MSG_NOT_RECEIVED)
        if self.errors_lst:
            self.is_successful = False
        else:
            self.is_successful = True



class Mb_Fan_Test(Mb_Test):
    ERR_FAN_SPEED_PERCENTAGE = "test time out,fan speed percentage is 0"
    TEST_TIME_OUT=30
    MB_VERSION_EXECPT = 13.2
    ERR_MB_VERSION_MSG = "motherboard version error"
    def __init__(self, sensor_obj, test_name):
        super(Mb_Fan_Test, self).__init__(sensor_obj, test_name)


    def run_test(self):
        self.resetParam()
        self.mSenser_sub_mb=zmqSubscriber("/Motherboard/mbAdvanceStatus", mbAdvanceStatus, self.callback_mbAdvanceStatus)
        self.analyze_results()
        self.mSenser_sub_mb.unregister()

    def resetParam(self):
        self.fan_speed_percentage=0
        self.is_successful = False
        self.errors_lst=[]

    def analyze_results(self):
        time_counter=0
        while True:
            if self.fan_speed_percentage!=0:
                if float(self.on_board_mb_version) == float(Mb_Fan_Test.MB_VERSION_EXECPT):
                    self.is_successful = True
                    break
                else:
                    self.errors_lst.append(Mb_Fan_Test.ERR_MB_VERSION_MSG)
                    self.is_successful = False
                    break
            sleep(1)
            time_counter+=1
            if time_counter==Mb_Fan_Test.TEST_TIME_OUT:
                #self.log_to_screen("test time out,please check the fan function")
                self.errors_lst.append(Mb_Fan_Test.ERR_FAN_SPEED_PERCENTAGE)
                self.is_successful = False
                break

    def callback_mbAdvanceStatus(self,msg):
        self.fan_speed_percentage = msg.fan_speed_percentage
        self.on_board_mb_version = msg.fw_version[0:len(msg.fw_version) - 1].strip().split(" ")[0]
        print("on board mb version:{}".format(self.on_board_mb_version))
class Mb_Cliff_Sensor_Test(Mb_Test):
    ERR_CLIFF_FAILED = "test time out,cliff sensor can not receve the msg form mcu"
    TEST_TIME_OUT=30
    def __init__(self, sensor_obj, test_name):
        super(Mb_Cliff_Sensor_Test, self).__init__(sensor_obj, test_name)


    def run_test(self):
        self.resetParam()
        self.syscommand_sub = zmqSubscriber("syscommand", nodeCommand, self.syscommand_callback)
        self.sensor_obj.roboxHelper.pub_sys_command(config.SYSCOMMAND_CAL_CLIFF_SENSOR_COMMAND)
        sleep(1)
        self.sensor_obj.roboxHelper.pub_sys_command("cliff_get_value")
        
        

    def resetParam(self):
        self.is_successful = False
        self.errors_lst=[]

    def analyze_results(self):
        time_counter=0
        while True:
            if self.is_successful:
                break
            sleep(1)
            time_counter+=1
            if time_counter==Mb_Cliff_Sensor_Test.TEST_TIME_OUT:
                #self.log_to_screen("test time out,please check the fan function")
                self.errors_lst.append(Mb_Cliff_Sensor_Test.ERR_CLIFF_FAILED)
                break

    def syscommand_callback(self,msg):
        if msg.command == "cliff_send_value": 
            cliff_info = msg.subCommand
            cliff_info_split = cliff_info.split("\n")
            left_current_value = cliff_info_split[9].split(":")[1]
            right_current_value = cliff_info_split[10].split(":")[1]
            error_description = cliff_info_split[12].split(":")[1]
            print("AAAAAAA:left_current_value:{} right_current_value:{}".format(left_current_value,right_current_value))
            print("BBBBBBBBBbbb:{}",type(left_current_value))
            if int(left_current_value) == 0 or int(right_current_value) == 0:
                self.errors_lst.append("left or right cliff current value is 0")
                self.errors_lst.append(error_description)
                self.is_successful = False
            elif int(left_current_value) > 80 and int(right_current_value) > 80:
                self.is_successful = True
                
                          
    
    

class Mb_DDR_Test(Mb_Test):
    ERR_DDR_FAILED = "DDR check fail"
    ERR_GPU_FAIL="GPU check fail"
    TEST_TIME_OUT=30
    def __init__(self, sensor_obj, test_name):
        super(Mb_DDR_Test, self).__init__(sensor_obj, test_name)

    def run_test(self):
        self.resetParam()
        memery_cmd = 'echo $(($(getconf _PHYS_PAGES) * $(getconf PAGE_SIZE) / (1024)))'
        memery_size = helpers.get_answer_from_cmd(memery_cmd)
        if int(memery_size) < config.MOTHERBOARD_MEMORY_SIZE:
            self.is_successful = False
            self.errors_lst.append(Mb_DDR_Test.ERR_DDR_FAILED)
            self.sensor_obj.log_to_screen("Memory size - Expected:{} OnBoard:{}".format(config.MOTHERBOARD_MEMORY_SIZE, memery_size))
        
        # check GPU devices
        gpu_path = config.MB_GPU_FREQ_PATH
        if not os.path.exists(gpu_path):
            self.is_successful = False
            self.errors_lst.append(Mb_DDR_Test.ERR_GPU_FAIL)
            self.sensor_obj.log_to_screen("GPU CHECK FAIL")

    def resetParam(self):
        self.is_successful = True
        self.errors_lst=[]


# usb board u disk test for headcard station
class USB_BOARD_U_DISK_TEST(Mb_Test):
    U_DISK_EXPECT_DEVICES_NUM = 4
    U_DISK_CHECK_FILE_MSG = "check u disk file fail"
    U_DISK_DEVICES_ID = "0951:1666"
    MIC_TEST_TIME_OUT = 120
    def __init__(self, sensor_obj, test_name):
        super(USB_BOARD_U_DISK_TEST,self).__init__(sensor_obj, test_name)
        self.usb_devices_num = 0
        self.errors_lst= []
        self.first_u_disk_name =""
        self.second_u_disk_name = ""
        self.tablet_name = ""
        self.wakeup_word_detected = False
        self.storage_device_list = []

    def run_test(self):
        self.resetParam()
        self.check_usb_devices()
        sleep(1)
        if int(self.usb_devices_num) != USB_BOARD_U_DISK_TEST.U_DISK_EXPECT_DEVICES_NUM:
            self.errors_lst.append("check  storage devices fail. expect:{} actual:{}".format(USB_BOARD_U_DISK_TEST.U_DISK_EXPECT_DEVICES_NUM,self.usb_devices_num))
            self.sensor_obj.log_to_screen("check  storage devices fail. expect:{} actual:{}".format(USB_BOARD_U_DISK_TEST.U_DISK_EXPECT_DEVICES_NUM,self.usb_devices_num))
            self.is_successful = False
        else:
            self.tablet_name=helpers.get_android_serial()
            self.sensor_obj.log_to_screen("tablet serial number:{}".format(self.tablet_name))
            self.get_u_disk_name()
            self.remove_u_disk_file()
            self.push_file_u_disk()
            self.check_u_disk_file()


    def resetParam(self):
        self.is_successful = True
        self.errors_lst=[]
        self.usb_devices_num = 0
        self.first_u_disk_name = ""
        self.second_u_disk_name = ""
        self.tablet_name = ""
        self.wakeup_word_detected = False

    def check_usb_devices(self):
        command = "adb shell ls /storage/"
        devices_list_origin = helpers.get_answer_from_cmd(command)
        storage_device_lists = devices_list_origin.split(" ")
        self.storage_device_list = [ x.strip() for x in storage_device_lists if x.strip()!=""]
        self.usb_devices_num = len(self.storage_device_list)
        print("android stroage devices:{} len:{}".format(self.storage_device_list,self.usb_devices_num))
        
        
    def get_u_disk_name(self):
        #command = "adb shell ls /storage/"
        #devices_list_origin = helpers.get_answer_from_cmd(command)
        #devices_list = devices_list_origin.split(" ")
        #devices_list = [ x.strip() for x in devices_list if x.strip()!=""]
        #print("android stroage devices:{}".format(devices_list))
        self.first_u_disk_name = self.storage_device_list[0]
        self.second_u_disk_name = self.storage_device_list[1]
        self.sensor_obj.log_to_screen("u disk name:{} and {}".format(self.first_u_disk_name,self.second_u_disk_name))

    def remove_u_disk_file(self):
        remove_first_file_command ="adb -s {} shell rm /storage/{}/android_tablet_test.txt".format(self.tablet_name,self.first_u_disk_name)
        first_content_text= helpers.get_answer_from_cmd(remove_first_file_command)
        remove_second_file_command ="adb -s {} shell rm /storage/{}/android_tablet_test.txt".format(self.tablet_name,self.second_u_disk_name)
        second_content_text= helpers.get_answer_from_cmd(remove_second_file_command)
        print("remove result:first:{} second:{}".format(first_content_text,second_content_text))

    def push_file_u_disk(self):
        first_command="adb -s {} push {} {}".format(self.tablet_name,config.APP_TABLET_RESULT_PATH,"/storage/{}".format(self.first_u_disk_name))
        first_push_result=helpers.get_answer_from_cmd(first_command)
        second_command="adb -s {} push {} {}".format(self.tablet_name,config.APP_TABLET_RESULT_PATH,"/storage/{}".format(self.second_u_disk_name))
        second_push_result=helpers.get_answer_from_cmd(second_command)
        print("push result:first:{} second:{}".format(first_push_result,second_push_result))
        
    def check_u_disk_file(self):
        check_first_command = "adb shell ls /storage/{}".format(self.first_u_disk_name)
        check_first_origin_data = helpers.get_answer_from_cmd(check_first_command)
        check_second_command = "adb shell ls /storage/{}".format(self.second_u_disk_name)
        check_second_origin_data = helpers.get_answer_from_cmd(check_second_command)
        if ("android_tablet_test.txt"  not in check_first_origin_data) or ("android_tablet_test.txt"  not in check_second_origin_data):
            self.is_successful = False
            self.errors_lst.append(USB_BOARD_U_DISK_TEST.U_DISK_CHECK_FILE_MSG)
            self.sensor_obj.log_to_screen(USB_BOARD_U_DISK_TEST.U_DISK_CHECK_FILE_MSG)
        else:
            # test headcard mic
            self.sensor_obj.log_to_screen("tablet u disk test pass")
            self.sensor_obj.log_to_screen("=======================================")
            self.mic_sub=zmqSubscriber("trigger_word_wakeup", Wakeup_word, self.trigger_word_wakeup_callback)
            test_time = 0
            while test_time < USB_BOARD_U_DISK_TEST.MIC_TEST_TIME_OUT:
                self.sensor_obj.log_to_screen("MIC wake up test,wait: {}s".format(USB_BOARD_U_DISK_TEST.MIC_TEST_TIME_OUT -test_time))
                if self.wakeup_word_detected:
                    self.sensor_obj.log_to_screen("MIC wake up test successful!!!!")
                    break
                test_time+= 1
                sleep(1)
            if test_time >= USB_BOARD_U_DISK_TEST.MIC_TEST_TIME_OUT:
                self.sensor_obj.log_to_screen("MIC wake up test fail!!!!")
                self.is_successful = False
                self.mic_sub.unregister()
        
    def trigger_word_wakeup_callback(self,msg):
        self.wakeup_word_detected = True
        print("{}".format(msg))   
