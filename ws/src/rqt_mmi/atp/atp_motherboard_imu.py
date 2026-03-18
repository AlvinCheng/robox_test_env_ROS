#!/usr/bin/env python
from utils import config
from time import sleep
from base.section_base import SectionBase
from generic_lib.msg import IMU
from utils.zmq_subscriber import zmqSubscriber
import numpy as np
from sensor_msgs.msg import Imu
from generic_lib.msg import mbAdvanceStatus
class ATPMotherboardIMU(SectionBase):
    SCAN_IMU_DATA_TIMES=50
    SCAN_IMU_RAW_DATA_TIMES=5
    def __init__(self):
        super(ATPMotherboardIMU, self).__init__(config.ATP_MB_IMU_TEST)

    def are_all_tests_ok(self):
        return self.sensor_result

    def start_calibration(self):
        self.start_test()
    
    def resetParams(self):
        self.imu_data_x=0
        self.imu_data_y=0
        self.imu_data_z=0
        self.counter_scan_imu_data=0
        self.sensor_result = False
        self.first_msg_data_x=0
        self.first_msg_data_y=0
        self.first_msg_data_z=0
        self.inital_first_msg=False
        self.imu_data_x_result=False
        self.imu_data_y_result=False
        self.imu_data_z_result=False
        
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
        self.imu_raw_data_x_avg_value=0
        self.imu_raw_data_y_avg_value=0
        self.imu_raw_data_z_avg_value=0
        self.imu_raw_data_validate_result=True
        self.charging_state=2
        self.section_status = config.SECTION_TESTING

    # def update_motherboard_imu_callback(self,msg):
    #     if not self.inital_first_msg:
    #         self.first_msg_data_x=msg.x
    #         self.first_msg_data_y=msg.y
    #         self.first_msg_data_z=msg.z
    #         self.inital_first_msg=True

    #     self.imu_data_x=msg.x
    #     self.imu_data_y=msg.y
    #     self.imu_data_z=msg.z

    def update_motherboard_imu_raw_data_callback(self,msg):
        self.imu_raw_data_x_value=msg.linear_acceleration.x
        self.imu_raw_data_y_value=msg.linear_acceleration.y
        self.imu_raw_data_z_value=msg.linear_acceleration.z
        self.imu_raw_data_angular_velocity_x=msg.angular_velocity.x
        self.imu_raw_data_angular_velocity_y=msg.angular_velocity.y
        self.imu_raw_data_angular_velocity_z=msg.angular_velocity.z
        


    def start_test(self):
        self.resetParams()
        self.log_to_screen("Motherboard IMU sensor testing\n")
        self.mSenser_sub_mb=zmqSubscriber("/Motherboard/mbAdvanceStatus", mbAdvanceStatus, self.callback_mbAdvanceStatus)
        time_counter=0
        while True:
            print "time_counter:{}---charging_state:{}".format(time_counter,self.charging_state)
            if self.charging_state==1:
                self.log_to_screen("OK,I am on homebase!")
                self.log_to_screen("please hold the robot still for 5 second!")
                self.stSensor_rwa_sub = zmqSubscriber("/imu/data_raw",Imu,self.update_motherboard_imu_raw_data_callback)
                self.mSenser_sub_mb=zmqSubscriber("/Motherboard/mbAdvanceStatus", mbAdvanceStatus, self.callback_mbAdvanceStatus)
                #self.stSensor_sub = zmqSubscriber("/Motherboard/euler",IMU,self.update_motherboard_imu_callback)
                self.analyze_messges_raw_data_imu() 
        	if not self.imu_raw_data_validate_result:
                    self.log_to_screen("IMU test failed")
            	    self.end_test()
                    return 
                self.log_to_screen("please start moving the robot at the orentation x,y,z...")
                self.analyze_messges()
                
                self.end_test()
                break
            elif self.charging_state==2:
                self.log_to_screen("Motherboard IMU sensor testing......")
                self.log_to_screen("Move robot to homeBase....")
            sleep(1) 
            time_counter+=1
            if time_counter==30:
                self.log_to_screen("Timeout,Please make sure you have pluged in the dock station")
                return
                 
        self.end_test() 

    def callback_mbAdvanceStatus(self, data):
        self.charging_state=data.charging
        if not self.inital_first_msg:
            self.first_msg_data_x=data.robot_rpy.x
            self.first_msg_data_y=data.robot_rpy.y
            self.first_msg_data_z=data.robot_rpy.z
            self.inital_first_msg=True

        self.imu_data_x=data.robot_rpy.x
        self.imu_data_y=data.robot_rpy.y
        self.imu_data_z=data.robot_rpy.z  
 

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
        self.log_to_screen("avarage raw data of imu z value:{}".format(self.imu_raw_data_z_avg_value))

        self.imu_raw_data_y_avg_value=np.nanmean(self.imu_raw_data_linear_acceleration_y_lst)
        self.log_to_screen("avarage raw data of imu y value:{}".format(self.imu_raw_data_y_avg_value))

        self.imu_raw_data_x_avg_value=np.nanmean(self.imu_raw_data_linear_acceleration_x_lst)
        self.log_to_screen("avarage raw data of imu x value:{}".format(self.imu_raw_data_x_avg_value))



        self.imu_raw_data_avg_angular_velocity_x=np.nanmean(self.imu_raw_data_angular_velocity_x_lst)
        self.log_to_screen("avarage raw data of imu angular_velocity_x value:{}".format(self.imu_raw_data_avg_angular_velocity_x))

        self.imu_raw_data_avg_angular_velocity_y=np.nanmean(self.imu_raw_data_angular_velocity_y_lst)
        self.log_to_screen("avarage raw data of imu angular_velocity_y value:{}".format(self.imu_raw_data_avg_angular_velocity_y))

        self.imu_raw_data_avg_angular_velocity_z=np.nanmean(self.imu_raw_data_angular_velocity_z_lst)
        self.log_to_screen("avarage raw data of imu angular_velocity_z value:{}".format(self.imu_raw_data_avg_angular_velocity_z))
        
        if abs(self.imu_raw_data_avg_angular_velocity_x)>=0.15:
            info_str="imu_raw_data_validate_result imu_raw_data_avg_angular_velocity_x :failed"
            self.send_failed_info(info_str)
            return

        if abs(self.imu_raw_data_avg_angular_velocity_y)>=0.15:
            info_str="imu_raw_data_validate_result imu_raw_data_avg_angular_velocity_y :failed"
            self.send_failed_info(info_str)
            return
        if abs(self.imu_raw_data_avg_angular_velocity_z)>=0.15:
            info_str="imu_raw_data_validate_result imu_raw_data_avg_angular_velocity_z :failed"
            self.send_failed_info(info_str)
            return

        if abs(self.imu_raw_data_x_avg_value)>=0.1:
            info_str="imu_raw_data_validate_result imu_raw_data_linear_acceleration_x :failed"
            self.send_failed_info(info_str)
            return
        if abs(self.imu_raw_data_y_avg_value)>=0.1:
            info_str="imu_raw_data_validate_result imu_raw_data_linear_acceleration_y :failed"
            self.send_failed_info(info_str)
            return
        if abs(self.imu_raw_data_z_avg_value-9.8)>0.1:
            info_str="imu_raw_data_validate_result imu_raw_data_linear_acceleration_z:failed"
            self.send_failed_info(info_str)
            return
        
        self.log_to_screen(config.STR_IMU_RAW_DATA_VALIDATE_SUCCESS)
        self.stSensor_rwa_sub.unregister()

    def send_failed_info(self,info_str):
        self.log_to_screen(config.STR_IMU_RAW_DATA_VALIDATE_FAILURE)
        self.log_to_screen(info_str)
        self.log_to_screen("make sure you pushed robot to Homebase and try again")
        self.imu_raw_data_validate_result=False
        self.stSensor_rwa_sub.unregister() 

        


    def analyze_messges(self):
         #check the imu data(x,y,z)
        while self.counter_scan_imu_data<self.SCAN_IMU_DATA_TIMES:
            sleep(1)
            print "counter_scan_imu_data:{} imu_data: x-->{} y-->{} z-->{}".format(self.counter_scan_imu_data,self.imu_data_x,self.imu_data_y,self.imu_data_z)
            if abs(self.imu_data_x-self.first_msg_data_x)>config.MOTHERBOARD_IMU_DATA_THRESHOLD:
                if not self.imu_data_x_result:
                    self.log_to_screen(config.STR_IMU_X_SUCCESS)
                self.imu_data_x_result=True

            if abs(self.imu_data_y-self.first_msg_data_y)>config.MOTHERBOARD_IMU_DATA_THRESHOLD:
                if not self.imu_data_y_result:
                    self.log_to_screen(config.STR_IMU_Y_SUCCESS)
                self.imu_data_y_result=True

            if abs(self.imu_data_z-self.first_msg_data_z)>config.MOTHERBOARD_IMU_DATA_Z_THRESHOLD:
                if not self.imu_data_z_result:
                    self.log_to_screen(config.STR_IMU_Z_SUCCESS)
                self.imu_data_z_result=True

            if self.imu_data_x_result and self.imu_data_z_result and self.imu_data_y_result and self.imu_raw_data_validate_result:
                self.sensor_result = True
                self.log_to_screen(config.STR_IMU_RESULT_SUCCESS)
                self.mSenser_sub_mb.unregister()
                return
            else:
                self.counter_scan_imu_data+=1

            if self.counter_scan_imu_data==self.SCAN_IMU_DATA_TIMES:
                self.sensor_result = False
                self.log_to_screen(config.STR_IMU_HINT)
                self.mSenser_sub_mb.unregister()
                self.stSensor_rwa_sub.unregister()
                return
           



