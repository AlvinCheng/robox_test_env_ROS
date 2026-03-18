#!/usr/bin/env python
# 





"""
TO - DO

  - add tf to tilt_node's r theta calculation, so tf will affect distances
  -
  -

"""

import sys
# import getpass
# sys.path.append("/home/{}/workspace/Robox/ROS/ws/src/calibrate_sensors/".format(getpass.getuser()))


import utils.helpers as helpers
import utils.config as config

import pickle
import os
from time import sleep
import sys
import time
import numpy as np
import math

from sensor_msgs.msg import LaserScan
from sensor_msgs.msg import PointCloud2
from geometry_msgs.msg import Twist

from nav_msgs.msg import Odometry
from generic_lib.msg import ProjectedDepth
from arduino_msg.msg import command
from std_msgs.msg import Int16
from std_msgs.msg import UInt16

from base.sensor_class import SensorBase
# import calibrate_sensors
from base.test_objects import TestClass
from base.test_objects import HeadCameraPointClass
import sensor_msgs.point_cloud2 as pc2


# --------------------------------------------------------------------------------------------
# TEST CLASSES
# --------------------------------------------------------------------------------------------

class Test_WallLength(TestClass):

    def __init__(self):

        TestClass.__init__(self, self.sensor_obj, config.WALL_NOISE_TEST_NAME)

    def start_test(self):
        pass
    def analyze_results(self):
        pass

    def print_test_summary(self):
        pass


class Test_CylDistance(TestClass):

    def __init__(self):

        TestClass.__init__(self, self.sensor_obj, config.WALL_NOISE_TEST_NAME)

    def start_test(self):
        pass
    def analyze_results(self):
        pass

    def print_test_summary(self):
        pass





class Test_CylMaxMinHeight(TestClass):

    ERR_BAD_CYL_HEIGHT_HIGH = "Head Camera Mis-Calculated Max Height"
    ERR_BAD_CYL_HEIGHT_LOW = "Head Camera Mis-Calculated Min Height"
    ERR_BAD_DISTACE = "Distance Difference From Object Too Big"
    ERR_BAD_ANGLE = "Angle Difference From Object Too Big"
    ERR_OBJECT_NOT_FOUND = "Test Object Not Found"
    ERR_BAD_HEIGHT = "Height Difference Too Big"
    ERR_NO_POINTS_IN_HEADCAM_MSG = "No Relevant Points Received In Messages"
    ERR_VALUES_ARE_NAN = "Some Values Are NAN"
    ERR_FALSE_ALARM = "Too Many False Alarms"

    MAX_HEIGHT_THRESH = 0.1 #meters
    MIN_HEIGHT_THRESH = 0.1 #meters
    DISTANCE_THRESH = 0.08 #meters
	#Roboteam Jack chan modify for tof camera calication optimization begin
    ANGLE_THRESH = 0.03 #rad
	#Roboteam Jack chan modify for tof camera calication optimization end
    HEIGHT_THRESH = 0.15

    TILT_DESIRED_ANGLE = -16

    RELEVANT_DIST_THRESH = 0.15
    RELEVANT_ANGLES_THRESH = 0.15#0.25

    NUM_OF_INDEXES_TO_SEARCH_OBJECT = 30
    FIND_OBJECT_WITH_LIDAR_RETRIES = 30

    TF_CALIBRATION_MIN_VAL = -0.15 #rad
    TF_CALIBRATION_MAX_VAL = 0.15 #rad
    TF_CALIBRATION_STEP = 0.01 #rad

    def __init__(self, headcam_tof_obj, object_to_look_at):

        TestClass.__init__(self, headcam_tof_obj, config.HEADCAM_MAX_HEIGHT_TEST_NAME)

        self.obj_to_look_at = object_to_look_at

        self.init_and_reset_params()

        self.calibration_mode = False
        self.pitch_calib_ok = False
        self.yaw_calib_ok = False
        self.estimated_yaw =0



    def init_and_reset_params(self):

        self.max_heights_lst = []
        self.min_heights_lst = []

        self.avg_cyl_angle_lst = []
        self.avg_cyl_dist_lst = []

        self.max_height = 100.0
        self.min_height = 100.0

        self.avg_max_height = 100.0
        self.avg_min_height = 100.0

        self.std_max_height = 100.0
        self.std_min_height = 100.0
        #fix the erro "Test_CylMaxMinHeight instance has no attribute 'max_height_diff'"
        self.max_height_diff=0.0
        #Jack.chan add on 2018.08.13 for begin
        self.avg_cyl_angle=0.0
        self.avg_cyl_dist=0.0
        self.std_cyl_angle = 0.0
        self.std_cyl_dist = 0.0
        self.expected_object_height = 0.0
        self.min_height_diff = 0.0
        self.cyl_dist_diff = 0.0
        self.cyl_angle_diff = 0.0
        self.lidar_cyl_dist=0.0
        self.lidar_cyl_angle=0.0
        #Jack.chan add on 2018.08.13 for end
        self.is_successful = False
        self.actual_object_height=0.0
        self.height_diff=0.0
  
        self.relevant_points=[]
        self.obs_points_angles_lst =[]
        self.obs_points_dis_lst =[]
        



    def start_test(self):

        # print self.sensor_obj.headCam_msg_lst
        # pass #already have scan msg lst
        desired_yaw = self.obj_to_look_at.angle
        desired_dist = self.obj_to_look_at.distance

        cur_hcam_yaw = self.sensor_obj.globalState.new_tf_dic[config.TF_CONFIG_TILT_DEPTH_YAW]
        cur_hcam_pitch = self.sensor_obj.globalState.new_tf_dic[config.TF_CONFIG_TILT_DEPTH_PITCH]
        print "start test:cur_hcam_yaw:{} cur_hcam_pitch:{}".format(cur_hcam_yaw,cur_hcam_pitch)
        self.sensor_obj.log_to_screen("start test:cur_hcam_yaw:{} cur_hcam_pitch:{}".format(cur_hcam_yaw,cur_hcam_pitch))
        self.sensor_obj.roboxHelper.pub_sys_command(config.UPDATE_TF_VALUE_COMMAND,"{} {}".format(cur_hcam_yaw,cur_hcam_pitch))
        sleep(5)

        print "\nSearching for calibration cylinder..."


    def wait_for_new_headCam_messages(self):

        print "\nRefreshing Head Camera Message List...\n"

        self.sensor_obj.headCam_msg_lst = []
        num_of_msgs = 0
        counter = 0
        good_msg_counter = 0
        while counter < 100 and good_msg_counter < 5:
            num_of_msgs = len(self.sensor_obj.headCam_msg_lst)
            counter +=1
            if num_of_msgs >= self.sensor_obj.NUM_OF_MSGS_TO_COLLECT:
                good_msg_counter += 1
            print( "{} - {} ".format(counter, num_of_msgs))
            sleep(0.1)
        if num_of_msgs < self.sensor_obj.NUM_OF_MSGS_TO_COLLECT:
            raise Exception(self.sensor_obj.ERROR_NO_HEADCAM_MSGS)

        print "collected {} new messeges".format(len(self.sensor_obj.headCam_msg_lst))

    def analyze_results(self):

        self.wait_for_new_headCam_messages()

        self.init_and_reset_params()

        # make a new list so it won't be changed while we are dealing with the data!!!
        # head_msg_lst = self.sensor_obj.headCam_msg_lst
        head_msg_lst = list(self.sensor_obj.headCam_msg_lst)
        #print "collected {} new messeges, {}".format(len(self.sensor_obj.headCam_msg_lst), self.sensor_obj.headCam_msg_lst)

        self.lidar_cyl_dist, self.lidar_cyl_angle = self.validate_object_with_lidar()
    
        for msg_num,msg in enumerate(head_msg_lst):
            self.relevant_points =[]
            self.obs_points_angles_lst =[]
            self.obs_points_dis_lst =[]
            self.relevant_points = self.get_relevant_points_by_range_and_theta(msg)
            #print "msg_num:{} relevant_points size:{}".format(msg_num,len(self.relevant_points))
            for point in self.relevant_points:
                angle = helpers.normalize_angle(-point.get_theta()) 
                #print "point:r:{} theta:{} height:{}".format(point.get_r(),angle,point.z)

            max_height = self.get_max_height_of_msg()
            min_height = self.get_min_height_of_msg()
            
            self.max_heights_lst.append(max_height)
            self.min_heights_lst.append(min_height)

            #avg_angle = np.nanmean([point.get_theta() for point in self.relevant_points])
            for point in self.relevant_points:
                if point.z >0.15:
                    self.obs_points_angles_lst.append(point.get_theta())
                    self.obs_points_dis_lst.append(point.get_r())

            avg_angle = np.nanmean(self.obs_points_angles_lst)

            avg_angle = helpers.normalize_angle(-avg_angle)

            #avg_dist = np.nanmean([point.get_r() for point in self.relevant_points])
            avg_dist = np.nanmean(self.obs_points_dis_lst)

            print "avg_dist:{} avg_angle:{} min height:{} max height:{}".format(avg_dist,avg_angle,min_height,max_height)

            self.avg_cyl_angle_lst.append(avg_angle)
            self.avg_cyl_dist_lst.append(avg_dist)



        self.max_height = round(max(self.max_heights_lst), config.DIGITS_TO_ROUND)
        self.min_height = round(min(self.min_heights_lst), config.DIGITS_TO_ROUND)
        
        self.avg_max_height = round(np.nanmean(self.max_heights_lst), config.DIGITS_TO_ROUND)
        self.avg_min_height = round(np.nanmean(self.min_heights_lst), config.DIGITS_TO_ROUND)

        self.std_max_height = round(np.nanstd(self.max_heights_lst), config.DIGITS_TO_ROUND)
        self.std_min_height = round(np.nanstd(self.min_heights_lst), config.DIGITS_TO_ROUND)

        self.avg_cyl_angle = round(np.nanmean(self.avg_cyl_angle_lst), config.DIGITS_TO_ROUND)
        self.avg_cyl_dist = round(np.nanmean(self.avg_cyl_dist_lst), config.DIGITS_TO_ROUND)

        # self.avg_cyl_dist = round(self.avg_cyl_dist * math.sin(math.radians(75)),config.DIGITS_TO_ROUND) # tilt angle to center of cyl(-15 is 75 )

        self.std_cyl_angle = round(np.nanstd(self.avg_cyl_angle_lst), config.DIGITS_TO_ROUND)
        self.std_cyl_dist = round(np.nanstd(self.avg_cyl_dist_lst), config.DIGITS_TO_ROUND)

        self.expected_object_height = self.obj_to_look_at.height
        self.actual_object_height = self.avg_max_height - self.avg_min_height ###CHEATING - avg to avg or max to min------------

        self.height_diff = abs(self.expected_object_height - self.actual_object_height)
        self.max_height_diff = abs(self.avg_max_height - self.obj_to_look_at.height)
        self.min_height_diff = abs(self.avg_min_height - 0.0)
        self.cyl_dist_diff = abs(self.avg_cyl_dist - self.obj_to_look_at.distance)

        self.cyl_angle_diff = abs(self.avg_cyl_angle - self.obj_to_look_at.angle)
        if self.cyl_angle_diff > config.BIG_ANGLE_NEED_TO_NORMALIZE:
            self.cyl_angle_diff = round(config.CONST_2_PI_RAD - self.cyl_angle_diff, config.DIGITS_TO_ROUND)



        self.errors_lst = []

        values_lst = [self.avg_max_height,self.avg_min_height,self.actual_object_height,self.cyl_angle_diff]
        for val in values_lst:
            if math.isnan(val):
                self.errors_lst.append(self.ERR_VALUES_ARE_NAN)
                break

        if self.max_height_diff > self.MAX_HEIGHT_THRESH:
            self.errors_lst.append(self.ERR_BAD_CYL_HEIGHT_HIGH)

        if self.min_height_diff > self.MIN_HEIGHT_THRESH:
            self.errors_lst.append(self.ERR_BAD_CYL_HEIGHT_LOW)

        if self.cyl_angle_diff > self.ANGLE_THRESH:
            self.errors_lst.append(self.ERR_BAD_ANGLE)

        if self.cyl_dist_diff > self.DISTANCE_THRESH:
            self.errors_lst.append(self.ERR_BAD_DISTACE)

        if self.height_diff > self.HEIGHT_THRESH:
            self.errors_lst.append(self.ERR_BAD_HEIGHT)

        if not self.errors_lst:
            self.is_successful = True

    def get_relevant_points_by_theta(self,msg):

        min_yaw = helpers.normalize_angle(self.lidar_cyl_angle - self.RELEVANT_ANGLES_THRESH)
        max_yaw = self.lidar_cyl_angle + self.RELEVANT_ANGLES_THRESH # EXCEEDS 2PI, good for comparison

        relevant_points = []

        for point in msg.points:

            point.r,point.thetha = helpers.get_r_teta_from_wheel_to_base_link(point.r, point.thetha)

            angle = helpers.normalize_angle(-point.thetha) # Depth publishes opposite from lidar, thus the "-"

            if angle >= min_yaw and angle <= max_yaw:
                relevant_points.append(point)

        return relevant_points

    def get_relevant_points_by_range(self, msg):

        min_dist = self.lidar_cyl_dist - self.RELEVANT_DIST_THRESH
        max_dist = self.lidar_cyl_dist + self.RELEVANT_DIST_THRESH

        relevant_points = []

        for point in msg.points:

            point.r,point.thetha = helpers.get_r_teta_from_wheel_to_base_link(point.r, point.thetha)

            if point.r >= min_dist and point.r <= max_dist:
                relevant_points.append(point)

        return relevant_points

    def get_relevant_points_by_range_and_theta(self, msg):
        min_dist = self.lidar_cyl_dist - self.RELEVANT_DIST_THRESH
        max_dist = self.lidar_cyl_dist + self.RELEVANT_DIST_THRESH
        min_yaw = helpers.normalize_angle(self.lidar_cyl_angle - self.RELEVANT_ANGLES_THRESH)
        max_yaw = self.lidar_cyl_angle + self.RELEVANT_ANGLES_THRESH # EXCEEDS 2PI, good for comparison
        point_num =0
        relevant_points = []
        #point.r,point.thetha = get_r_teta_from_base_link(point.r, point.thetha)
        points=pc2.read_points(msg)
        
        for p in pc2.read_points(msg, field_names=("x", "y", "z"), skip_nans=True):
            headCameraPoint = HeadCameraPointClass(p[0],p[1],p[2])
            point_num+=1
            angle = helpers.normalize_angle(-headCameraPoint.get_theta()) # Depth publishes opposite from lidar, thus the "-"

            if angle >= min_yaw and angle <= max_yaw and headCameraPoint.get_r() >= min_dist and headCameraPoint.get_r() <= max_dist:
                relevant_points.append(headCameraPoint)
        #print "cloud points size:{}".format(point_num)
                

        return relevant_points

    def get_max_height_of_msg(self):
        if not self.relevant_points:
            return np.nan
            #raise Exception(self.ERR_NO_POINTS_IN_HEADCAM_MSG)
        max_height = max([point.z for point in self.relevant_points])
        return round(max_height,config.DIGITS_TO_ROUND)

    def get_min_height_of_msg(self):
        if not self.relevant_points:
            return np.nan
            #raise Exception(self.ERR_NO_POINTS_IN_HEADCAM_MSG)
        min_height = min([point.z for point in self.relevant_points])
        return round(min_height,config.DIGITS_TO_ROUND)


    def get_min_height_point_of_msg(self, msg):
        if not msg.points:
            # return np.nan

            raise Exception(self.ERR_NO_POINTS_IN_HEADCAM_MSG)

        min_height_point = None

        for point in msg.points:
            if min_height_point is None:
                min_height_point = point
            else:
                if point != None and point.min < min_height_point.min:
                    min_height_point = point

        return min_height_point

    def validate_object_with_lidar(self):

        last_scam = self.sensor_obj.last_scam_msg

        retries = self.FIND_OBJECT_WITH_LIDAR_RETRIES

        while retries:

            last_scam = self.sensor_obj.last_scam_msg
            
            r_theta = helpers.get_exact_range_and_angle_of_object_at_expected_angle(last_scam,
                                                                                              self.obj_to_look_at.angle,
                                                                                              self.obj_to_look_at,
                                                                                              self.NUM_OF_INDEXES_TO_SEARCH_OBJECT,
                                                                                              self.sensor_obj.logger)
            print r_theta
            if  r_theta:
                self.sensor_obj.logger.debug("[try num: {}]  Lidar found object at -   r: {}   theta: {} \n".format(self.FIND_OBJECT_WITH_LIDAR_RETRIES - retries + 1,
                                                                                         r_theta[0], r_theta[1]))
                print("[try num: {}]  Lidar found object at -   r: {}   theta: {} \n".format(self.FIND_OBJECT_WITH_LIDAR_RETRIES - retries + 1,
                                                                                         r_theta[0], r_theta[1]))
                return r_theta

            else:
                retries -= 1

        raise Exception(self.ERR_OBJECT_NOT_FOUND)
        # return None

    def print_test_summary(self):

        print "Max Height           : {}".format(self.max_height)
        print "Average Max Height   : {}".format(self.avg_max_height)
        print "STD Max Height       : {}\n ".format(self.std_max_height)

        print "Min Height           : {}".format(self.min_height)
        print "Average Min Height   : {}".format(self.avg_min_height)
        print "STD Min Height       : {}\n ".format(self.std_min_height)

        print "Expected Height      : {}".format(self.obj_to_look_at.height)
        print "Height By Camera     : {}".format(self.actual_object_height)
        print "Height Diff          : {} ( {} ) \n".format(self.height_diff,self.HEIGHT_THRESH)

        print "Max Height Diff      : {} ( {} )".format(self.max_height_diff,self.MAX_HEIGHT_THRESH)
        print "Min Height Diff      : {} ( {} )\n".format(self.min_height_diff,self.MIN_HEIGHT_THRESH)

        print "Tested Object        : {}\n".format(self.obj_to_look_at.name)
        print "   Expected Distance    : {}".format(self.obj_to_look_at.distance)
        print "   Distance By Lidar    : {}".format(self.lidar_cyl_dist)
        print "   Distance By Camera   : {}".format(self.avg_cyl_dist)
        print "   Distance Diff        : {} ( {} ) \n".format(self.cyl_dist_diff,self.DISTANCE_THRESH)

        print "   Expected Angle       : {}".format(self.obj_to_look_at.angle)
        print "   Angle By Lidar       : {}".format(self.lidar_cyl_angle)
        print "   Angle By Camera      : {}".format(self.avg_cyl_angle)
        print "   Angle Diff           : {} ( {} )".format(self.cyl_angle_diff, self.ANGLE_THRESH)


    def log_test_summary_to_screen(self):
        s = "Max Height           : {} \n".format(self.max_height)
        s += "Average Max Height   : {} \n".format(self.avg_max_height)
        s += "STD Max Height       : {}\n ".format(self.std_max_height)

        s += "Min Height           : {} \n".format(self.min_height)
        s += "Average Min Height   : {} \n".format(self.avg_min_height)
        s += "STD Min Height       : {}\n ".format(self.std_min_height)

        s += "Expected Height      : {} \n".format(self.obj_to_look_at.height)
        s += "Height By Camera     : {} \n".format(self.actual_object_height)
        s += "Height Diff          : {} ( {} )\n".format(self.height_diff,self.HEIGHT_THRESH)

        s += "Max Height Diff      : {} ( {} ) \n".format(self.max_height_diff,self.MAX_HEIGHT_THRESH)
        s += "Min Height Diff      : {} ( {} )\n".format(self.min_height_diff,self.MIN_HEIGHT_THRESH)

       

        s += "Tested Object        : {}\n".format(self.obj_to_look_at.name)
        s += "   Expected Distance    : {} \n".format(self.obj_to_look_at.distance)
        s += "   Distance By Lidar    : {} \n".format(self.lidar_cyl_dist)
        s += "   Distance By Camera   : {} \n".format(self.avg_cyl_dist)
        s += "   Distance Diff        : {} ( {} )\n".format(self.cyl_dist_diff, self.DISTANCE_THRESH)

        s += "   Expected Angle       : {} \n".format(self.obj_to_look_at.angle)
        s += "   Angle By Lidar       : {} \n".format(self.lidar_cyl_angle)
        s += "   Angle By Camera      : {} \n".format(self.avg_cyl_angle)
        s += "   Angle Diff           : {} ( {} )\n".format(self.cyl_angle_diff, self.ANGLE_THRESH)

        if self.calibration_mode:
            if self.is_successful:
                s += "\nTest Result:  SUCCESS"
            else:
                s += "\nTest Result:  FAIL"
        self.sensor_obj.log_to_screen(s)

    def recalibrate_headCam_tilt_tf(self):

        self.calibration_mode = True
        self.pitch_calib_ok = False
        self.yaw_calib_ok = False

        self.calibration_err_lst = self.errors_lst

        print "\nRecalibrating TF values to find perfect match...\n"

        cur_hcam_yaw = self.sensor_obj.globalState.new_tf_dic[config.TF_CONFIG_TILT_DEPTH_YAW]
        print "cur_hcam_yaw:{}".format(cur_hcam_yaw)
        
        # if self.avg_cyl_angle < self.obj_to_look_at.angle:
        #     self.estimated_yaw = cur_hcam_yaw + self.cyl_angle_diff
        # else:
        #     self.estimated_yaw = cur_hcam_yaw - self.cyl_angle_diff
        if self.avg_cyl_angle < self.obj_to_look_at.angle:
            self.estimated_yaw = cur_hcam_yaw - self.cyl_angle_diff
        else:
            self.estimated_yaw = cur_hcam_yaw + self.cyl_angle_diff
        print "cur_hcam_yaw:{} estimated_yaw:{} cyl_angle_diff:{}".format(cur_hcam_yaw,self.estimated_yaw,self.cyl_angle_diff)
        self.sensor_obj.log_to_screen("cur_hcam_yaw:{} estimated_yaw:{} cyl_angle_diff:{}".format(cur_hcam_yaw,self.estimated_yaw,self.cyl_angle_diff))
        

       # find best pitch
        cur_hcam_pitch = self.sensor_obj.globalState.new_tf_dic[config.TF_CONFIG_TILT_DEPTH_PITCH]
        pitch_tf_vals = helpers.frange(cur_hcam_pitch + self.TF_CALIBRATION_MIN_VAL,
                                 cur_hcam_pitch + self.TF_CALIBRATION_MAX_VAL,
                                 self.TF_CALIBRATION_STEP)

        self.pitch_val_to_calib = self.find_pitch_best_tf_param(pitch_tf_vals)
        if self.pitch_val_to_calib == None:
            self.pitch_val_to_calib = config.TILT_PITCH

        # find best yaw

        yaw_tf_vals = helpers.frange(self.estimated_yaw + self.TF_CALIBRATION_MIN_VAL,
                                 self.estimated_yaw + self.TF_CALIBRATION_MAX_VAL,
                                 self.TF_CALIBRATION_STEP)

        self.yaw_val_to_calib = self.find_yaw_best_tf_param(yaw_tf_vals)
        if self.yaw_val_to_calib == None:
            self.yaw_val_to_calib = config.TILT_YAW
 

        #check if calibration successful:
        if self.yaw_calib_ok and self.pitch_calib_ok:
            self.calibration_success = True
        else:
            self.calibration_success = False

        return self.calibration_success


    def find_pitch_best_tf_param(self,lst_of_tf_vals):

        min_err_diff_val = None
        best_pitch_val = None

        param_name = config.TF_CONFIG_TILT_DEPTH_PITCH

        relevant_errors = [self.ERR_BAD_HEIGHT,
                           self.ERR_BAD_CYL_HEIGHT_HIGH,
                           self.ERR_BAD_CYL_HEIGHT_LOW,
                           self.ERR_VALUES_ARE_NAN]

        has_err = any(err in relevant_errors for err in self.calibration_err_lst)
        if not has_err:
            print "\n\n * No Pitch Errors. No need to calibrate pitch *"
            sleep(2)
            self.pitch_calib_ok = True
            return config.TILT_PITCH

        counter = 0
        num_of_iterations = len(lst_of_tf_vals)

        counter_error_increasing = 0
        last_diff_val = 0
        for val in lst_of_tf_vals:

            helpers.print_dashed_line()

            self.sensor_obj.roboxHelper.pub_sys_command(config.UPDATE_TF_VALUE_COMMAND,"{} {}".format(self.estimated_yaw,val))
            sleep(5)
            
            counter += 1
            print "\nIteration   {} / {} \n    {} : {} \n".format(counter,num_of_iterations,param_name,val)
            self.sensor_obj.log_to_screen("\nIteration   {} / {} \n    {} : {} \n".format(counter, num_of_iterations, param_name, val))

            self.analyze_results()
            # self.print_calibration_results()

            print ""
            print "Average Max Height   : {}".format(self.avg_max_height)
            print "Max Height           : {}    \n".format(self.max_height)

            print "Average Min Height   : {}".format(self.avg_min_height)
            print "Min Height           : {}\n".format(self.min_height)

            print "Expected Height      : {}".format(self.obj_to_look_at.height)
            print "Height By Camera     : {}".format(self.actual_object_height)
            print "Height Diff          : {}\n".format(self.height_diff)

            print "Max Height Diff      : {}".format(self.max_height_diff)
            print "Min Height Diff      : {}\n".format(self.min_height_diff)

            if self.is_successful:
                print "\nTest Result:  SUCCESS"
            else:
                print "\nTest Result:  FAIL"

            self.print_errors_lst()

            self.log_test_summary_to_screen()

            #find if any relevant error in the error lst
            has_err = any(err in relevant_errors for err in self.errors_lst)
            print "has_err:{}".format(has_err)
            if not has_err:
                if not min_err_diff_val:
                    min_err_diff_val = self.max_height_diff
                    best_pitch_val = val
                elif self.max_height_diff < min_err_diff_val:
                    min_err_diff_val = self.max_height_diff
                    best_pitch_val = val
            # if error is increasing by 2 times, we should stop searching and return with what we had
            if last_diff_val < self.max_height_diff:
		last_diff_val = self.max_height_diff
                counter_error_increasing += 1
            else:
                #last_diff_val = 0
		last_diff_val = self.max_height_diff
                counter_error_increasing = 0
	    
            print "Error counter {}------best_pitch_val {}------last_diff_val {}".format(counter_error_increasing,best_pitch_val,last_diff_val)
            if counter_error_increasing > 3:
                print "Error increased by 3 times, stop searching"
                break
	print "\n  best_pitch_val--------- : {}  *** \n".format(best_pitch_val)
        helpers.print_dashed_line()
        if best_pitch_val != None:
            print "\n  *** Found Valid Pitch Val : {}  *** \n".format(best_pitch_val)
            self.pitch_calib_ok = True
            # sleep(3)
            return best_pitch_val
        else:
            print "\n\n\n  *** Could Not Find Optimal Pitch Val! *** \n\n"

        return None


    def find_yaw_best_tf_param(self, lst_of_tf_vals):

        min_err_diff_val = None
        best_yaw_val = None
        param_name = config.TF_CONFIG_TILT_DEPTH_YAW

        relevant_errors = [self.ERR_BAD_ANGLE,self.ERR_VALUES_ARE_NAN]

        has_err = any(err in relevant_errors for err in self.calibration_err_lst)
        if not has_err:
            print "\n\n * No Yaw Errors. No need to calibrate Yaw *"
            self.yaw_calib_ok = True
            # sleep(2)
            return config.TILT_YAW

        counter = 0
        num_of_iterations = len(lst_of_tf_vals)

        counter_error_increasing = 0
        last_diff_val = 0
        for val in lst_of_tf_vals:

            helpers.print_dashed_line()
            self.sensor_obj.roboxHelper.pub_sys_command(config.UPDATE_TF_VALUE_COMMAND,"{} {}".format(val,self.pitch_val_to_calib))
            sleep(5)

            counter += 1
            print "\nIteration   {} / {} \n    {} : {} \n".format(counter, num_of_iterations, param_name, val)
            self.sensor_obj.log_to_screen("\nIteration   {} / {} \n    {} : {} \n".format(counter, num_of_iterations, param_name, val))
            self.analyze_results()
            print ""
            print "   Expected Distance    : {}".format(self.obj_to_look_at.distance)
            print "   Distance By Lidar    : {}".format(self.lidar_cyl_dist)
            print "   Distance By Camera   : {}".format(self.avg_cyl_dist)
            print "   Distance Diff        : {}\n".format(self.cyl_dist_diff)

            print "   Expected Angle       : {}".format(self.obj_to_look_at.angle)
            print "   Angle By Lidar       : {}".format(self.lidar_cyl_angle)
            print "   Angle By Camera      : {}".format(self.avg_cyl_angle)
            print "   Angle Diff           : {}".format(self.cyl_angle_diff)

            if self.is_successful:
                print "\nTest Result:  SUCCESS"
            else:
                print "\nTest Result:  FAIL"

            self.print_errors_lst()
            self.log_test_summary_to_screen()
            # find if any relevant error in the error lst
            has_err = any(err_msg in relevant_errors for err_msg in self.errors_lst)
            print "has_err {}".format(has_err)
            if not has_err:
                if not min_err_diff_val:
                    min_err_diff_val =  self.cyl_angle_diff
                    best_yaw_val = val
                elif self.cyl_angle_diff < min_err_diff_val:
                    min_err_diff_val =  self.cyl_angle_diff
                    best_yaw_val = val
            # if error is increasing by 2 times, we should stop searching and return with what we had
            if last_diff_val < self.cyl_angle_diff:
                last_diff_val = self.cyl_angle_diff
                counter_error_increasing += 1
            else:
                last_diff_val = 0
                counter_error_increasing = 0
            print "Error counter {}".format(counter_error_increasing)
            if counter_error_increasing > 3:
                print "Error increased by 3 times, stop searching"
                break

        if best_yaw_val != None:
            print "\n\n\n   *** Found Valid Yaw Val : {}  *** \n\n".format(best_yaw_val)
            self.sensor_obj.log_to_screen("\n\n\n   *** Found Valid Yaw Val : {}  *** \n\n".format(best_yaw_val))
            self.yaw_calib_ok = True
            #sleep(3)
            return best_yaw_val
        else:
            print "\n\n\n  *** Could Not Find Optimal Yaw Val! *** \n\n"

        return None

    def create_tf_backup_directory(self):

        if not os.path.exists(config.TF_CONFIG_BACKUP_FILES_PATH):
            os.mkdir(config.TF_CONFIG_BACKUP_FILES_PATH)

    def update_calibration_params(self):
        self.sensor_obj.globalState.new_tf_dic[config.TF_CONFIG_TILT_DEPTH_YAW] = self.yaw_val_to_calib
        self.sensor_obj.globalState.new_tf_dic[config.TF_CONFIG_TILT_DEPTH_PITCH] = self.pitch_val_to_calib

    def print_calibration_results(self):


        helpers.print_dashed_line()

        print "\nHeadCam TF Calibration Results:\n\n"
        if not self.calibration_success:

            print "   *** HeadCam Calibration Failed!!  ***\n\n      -  {}\n".format(self.errors_lst)

            if not self.pitch_calib_ok:
                print "\n  -  Error Calibrating Pitch TF!"
            else:
                print "   -  {} : {}".format(config.TF_CONFIG_TILT_DEPTH_PITCH, self.pitch_val_to_calib)
            if not self.yaw_calib_ok:
                print "\n  -  Error Calibrating Yaw TF!"
            else:
                print "   -  {} : {}".format(config.TF_CONFIG_TILT_DEPTH_YAW, self.yaw_val_to_calib)
        else:

            print "\n  *** HeadCam Calibrated Successfully :) *** \n\n"
            print "   -  {} : {}".format(config.TF_CONFIG_TILT_DEPTH_PITCH, self.pitch_val_to_calib)
            print "   -  {} : {}".format(config.TF_CONFIG_TILT_DEPTH_YAW, self.yaw_val_to_calib)

        helpers.print_dashed_line()

    def send_calibration_results_to_screen(self):
        s = "========================================\n"
        s += "\nHeadCam TF Calibration Results:\n\n"
        if not self.calibration_success:

            s += "   *** HeadCam Calibration Failed!!  ***\n\n      "
			
            if not self.pitch_calib_ok:
                s+= "\n  -  Error Calibrating Pitch TF!\n"
            else:
                s+= "   -  {} : {}\n".format(config.TF_CONFIG_TILT_DEPTH_PITCH, self.pitch_val_to_calib)
            if not self.yaw_calib_ok:
                s+= "\n  -  Error Calibrating Yaw TF!\n"
            else:
                s+= "   -  {} : {}\n".format(config.TF_CONFIG_TILT_DEPTH_PITCH, self.yaw_val_to_calib)

        else:

            s+= "\n\n  *** HeadCam Calibrated Successfully :) *** \n\n"
            s+= "   -  {} : {}\n".format(config.TF_CONFIG_TILT_DEPTH_PITCH, self.pitch_val_to_calib)
            s+= "   -  {} : {}\n".format(config.TF_CONFIG_TILT_DEPTH_YAW, self.yaw_val_to_calib)

        s += "========================================\n"
        self.sensor_obj.log_to_screen(s)
