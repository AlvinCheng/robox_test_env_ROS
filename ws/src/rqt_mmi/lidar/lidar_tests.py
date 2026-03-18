
# --------------------------------------------------------------------------------------------
# TEST CLASSES
# --------------------------------------------------------------------------------------------
from utils import config
from utils import helpers
import os
from time import sleep
import numpy as np
import math
import logging
from sensor_msgs.msg import LaserScan
# from base.sensor_class import SensorBase
# # import calibrate_sensors
from base.test_objects import TestClass
from base.test_objects import TestCylinder
from base.section_base import SectionBase
import cmath

class Test_DistanceFromWall(TestClass):

    ERROR_WALL_NOT_RECOGNIZED = "Wall Not Found"
    ERROR_WALL_DIST_NOT_ACCURATE = "Wall Distance Not Accurate"
    ERROR_NOT_ENOUGH_INDEXES = "Not Enough Indexes Recognized Wall"
    ERROR_OFFSET_ANGLE = "Zero Angle Not Accurate"

    WALL_DIST_ACCURACY_THRESH = 0.03
    WALL_DIST_ACCURACY_LH_THRESH = 0.03
    MID_ANGLE_OFFSET_DIFF_THRESH = 7
    
    def __init__(self, lidar_calib):

        TestClass.__init__(self,lidar_calib,config.WALL_DISTANCE_TEST_NAME)
        
        self.wall = self.sensor_obj.front_wall_obj
        self.accuracy = 0.0
        #fix "instance has no attribute num_of_expected_wall_scans" error
        self.resetParams()

    def resetParams(self):
        #Jack.chan add on 2018.08.13 for begin
        self.each_scan_len=0.0
        self.mid_angle_diff=0.0
        self.is_successful=True
        self.num_of_angles_to_left=0
        self.num_of_angles_to_right=0
        self.min_successful_indexes=0
        self.mid_angle_diff=0.0
        self.num_of_expected_wall_scans=0.0
        self.mid_idx = 0
        self.wall.successful_indexes=[]
        self.wall.tested_indexes=[]
        self.errors_lst=[]
        self.wall.num_of_successful_indexes=0
        self.wall.results_by_idx=[]
        #Jack.chan add on 2018.08.13 for end
    def start_test(self):
        self.resetParams()
        # if self.sensor_obj.lidar_type == config.LIDAR_TYPE_BLUESEA_50C:
        #     self.mid_idx = self.sensor_obj.num_of_angles_per_scan / 2
 

        self.each_scan_len = self.wall.distance * math.tan((self.sensor_obj.angle_increment))
        self.num_of_expected_wall_scans = int(self.wall.length / abs(self.each_scan_len)) + 1  # hamsa law

        self.min_successful_indexes = int((self.num_of_expected_wall_scans * 0.7))  # 70 percent for now

        self.sensor_obj.logger.debug("num_of_angles_per_scan : {}".format(self.sensor_obj.num_of_angles_per_scan))
        self.sensor_obj.logger.debug("mid_idx : {}".format(self.mid_idx))
        
        tested_indexes = range(self.mid_idx - config.ANGLE_IDX_ERROR_THRESH,
                                         self.mid_idx + config.ANGLE_IDX_ERROR_THRESH + 1)
        if self.sensor_obj.lidar_type == config.LIDAR_TYPE_BLUESEA_50C:
              tested_indexes = range(self.mid_idx - config.ANGLE_IDX_ERROR_THRESH_BLUESEA,
                                         self.mid_idx + config.ANGLE_IDX_ERROR_THRESH_BLUESEA + 1)
              #need normalize index here
                                         
        self.wall.tested_indexes = [ self.sensor_obj.fix_index_boundary(angle_idx) for angle_idx in tested_indexes ]

        self.sensor_obj.logger.debug("tested_indexes : {}\n".format(self.wall.tested_indexes))
        print "wall.tested_indexes:{}".format(len(self.wall.tested_indexes))
        for angle_idx in self.wall.tested_indexes:
            avg_obj = self.sensor_obj.avg_scam_results_idx[angle_idx]
            result = self.sensor_obj.compare_avg_obj_to_test_obj(avg_obj,self.wall)
            self.sensor_obj.logger.debug("[{:<3}] avg_range: {:<5}    diff: {:<5}    percent: {:<3}    err_msg: {:<5}  result_ok: {:<5}".format(result.idx,result.avg_range,
                                                                                  result.diff,result.recognition_percent,result.err_msg,result.ok))
            self.wall.results_by_idx.append(result)

    def calc_mid_angle(self):

        num_of_scans = (self.sensor_obj.num_of_angles_per_scan -  self.wall.min_idx) + self.wall.max_idx
        mid_idx = num_of_scans / 2
        mid_idx = self.wall.min_idx + mid_idx
        if mid_idx >= self.sensor_obj.num_of_angles_per_scan:
            mid_idx -= self.sensor_obj.num_of_angles_per_scan
        return mid_idx

    def analyze_results(self):

        # self.each_scan_len = self.wall.distance * math.tan(self.sensor_obj.angle_increment)
        # self.num_of_expected_wall_scans = int(self.wall.length / self.each_scan_len) + 1  # hamsa law

        self.wall.analyze_object_results()

        self.make_sure_zero_angle_is_in_the_middle()

        self.is_successful = True


        if self.wall.num_of_successful_indexes < self.min_successful_indexes:
            self.errors_lst.append(self.ERROR_NOT_ENOUGH_INDEXES)
            self.is_successful = False


        if not self.wall.recognized:
            self.errors_lst.append(self.ERROR_WALL_NOT_RECOGNIZED)
            self.is_successful = False
            # self.stop_test = True
        print "current lidar type:{}".format(self.sensor_obj.lidar_type)
        if self.sensor_obj.lidar_type == config.LIDAR_TYPE_BLUESEA_50C:
            if self.wall.distance_diff > self.WALL_DIST_ACCURACY_LH_THRESH:
                self.errors_lst.append(self.ERROR_WALL_DIST_NOT_ACCURATE)
                self.is_successful = False
        else:
            if self.wall.distance_diff > self.WALL_DIST_ACCURACY_THRESH:
                self.errors_lst.append(self.ERROR_WALL_DIST_NOT_ACCURATE)
                self.is_successful = False

        if self.mid_angle_diff > self.MID_ANGLE_OFFSET_DIFF_THRESH:
            self.errors_lst.append(self.ERROR_OFFSET_ANGLE)
            self.is_successful = False


        # if self.is_successful:
        #     self.accuracy = round(100.0 - (self.wall.distance_diff / self.wall.distance *100),config.DIGITS_TO_ROUND)

    def make_sure_zero_angle_is_in_the_middle(self):

        self.angles_to_left = []
        self.angles_to_right = []
        for idx in self.wall.successful_indexes:
            print "make_sure_zero_angle_is_in_the_middle idx:{}".format(idx)
            # if self.sensor_obj.lidar_type == config.LIDAR_TYPE_BLUESEA_50C:
            #     if idx > self.mid_idx:
            #         self.angles_to_left.append(idx)
            #     else:
            #         self.angles_to_right.append(idx)
            # else:
            if idx == 0:
                continue
            elif idx > 50:
                self.angles_to_left.append(idx)
            else:
                self.angles_to_right.append(idx)

        self.num_of_angles_to_left = len(self.angles_to_left)
        self.num_of_angles_to_right = len(self.angles_to_right)
        self.mid_angle_diff = abs(self.num_of_angles_to_left - self.num_of_angles_to_right)


        self.sensor_obj.logger.debug("")
        self.sensor_obj.logger.debug("Angles to the left  : {}".format(self.angles_to_left))
        self.sensor_obj.logger.debug("Angles to the right : {}".format(self.angles_to_right))
        self.sensor_obj.logger.debug("Mid Angle Diff      : {}".format(self.mid_angle_diff))


    def print_test_summary(self):

        print "Object Distance            : {}".format(self.wall.distance)
        print "Avg Distance By Laser      : {}".format(self.wall.avg_dist)
        print "Distance Difference        : {} ( {} )".format(self.wall.distance_diff,self.WALL_DIST_ACCURACY_THRESH)
        print "Scans STD                  : {} \n".format(self.wall.avg_std)
        # print "Distance Accuracy          : {} % \n".format(self.accuracy)
        print "Num of Tested Indexes      : {} ".format(len(self.wall.tested_indexes))
        print "Num of Expected Wall Scans : {} ".format(self.num_of_expected_wall_scans)
        # print "Successfull Indexes        : {} ".format(len(self.wall.successful_indexes))
        print "Num of Successfull Indexes : {}  ( {} )\n".format(self.wall.num_of_successful_indexes,self.min_successful_indexes)
        print "Indexes to the left        : {} " .format(self.num_of_angles_to_left)
        print "Indexes to the right       : {} ".format(self.num_of_angles_to_right)
        print "Offset Angle idx diff      : {} ( {} )".format(self.mid_angle_diff,self.MID_ANGLE_OFFSET_DIFF_THRESH)

    def send_test_result_to_ui(self):
        TestClass.send_test_result_to_ui(self) 
        self.sensor_obj.log_to_screen("Object Distance            : {}".format(self.wall.distance))
        self.sensor_obj.log_to_screen("Avg Distance By Laser            : {}".format(self.wall.avg_dist))
        self.sensor_obj.log_to_screen("Scans STD             : {}".format(self.wall.avg_std))
        self.sensor_obj.log_to_screen("Distance Difference           : {} ( {} )".format(self.wall.distance_diff,self.WALL_DIST_ACCURACY_THRESH))
        self.sensor_obj.log_to_screen("Object Distance            : {}".format(self.wall.distance))
        self.sensor_obj.log_to_screen("Num of Tested Indexes      : {} ".format(len(self.wall.tested_indexes)))
        self.sensor_obj.log_to_screen("Num of Expected Wall Scans : {} ".format(self.num_of_expected_wall_scans))
        self.sensor_obj.log_to_screen("Num of Successfull Indexes : {}  ( {} )".format(self.wall.num_of_successful_indexes,self.min_successful_indexes))
        self.sensor_obj.log_to_screen("Indexes to the left        : {} ".format(self.num_of_angles_to_left))
        self.sensor_obj.log_to_screen("Indexes to the right        : {} ".format(self.num_of_angles_to_right))
        self.sensor_obj.log_to_screen("Offset Angle idx diff      : {} ( {} )".format(self.mid_angle_diff,self.MID_ANGLE_OFFSET_DIFF_THRESH))

        # if not self.is_successful:
        #     print "\nFailure Messeges:"
        #
        #     for res in self.wall.results_by_idx:
        #
        #         print "  [{}] : {}".format(res.idx,res.err_msg)

    # def generate_output_dictionary(self):
    #
    #
    #     self.params_to_print = self.wall.__dict__
    #     # self.params_to_print["Distance Difference"] = self.wall.distance_diff
    #     # self.params_to_print["Distance STD"] = self.wall.avg_std
    #     # self.pa
    #     # self.params_to_print["First Succesful Index"] = self.wall.first_successful_index
    #     # self.params_to_print["Num Of Succesful Indexes"] = " {} / {} ".format(self.wall.num_of_successful_indexes,
    #     #                                                                       len(self.wall.results_by_idx))

    # def write_results_to_file(self):
    #
    #     pass



class Test_NoiseNearWall(TestClass):

    MIN_NUM_OF_WALL_SCANS = 4
    NUM_OF_EXTRA_SCANS_TO_CHECK = 15
    WALL_NOISE_THRESH = 0.05
    WALL_LENGTH_THRESH = 0.1
    NUM_OF_WALL_SCANS_THRESH = 3

    ERROR_BIG_WALL_SCANS_DIFF = "Big Wall Scans Difference"
    ERROR_WALL_LENGTH_NOISE_DIFF_TOO_BIG = "Big Difference In Wall Length(with noise)"
    ERROR_WALL_LENGTH_DIFF_TOO_BIG = "Big Difference In Wall Length(first to last scans)"
    ERROR_WALL_NOISE_TO_BIG = "Wall Is Too Noisy"

    def __init__(self, lidar_calib):

        TestClass.__init__(self, lidar_calib,config.WALL_NOISE_TEST_NAME)

        self.wall = self.sensor_obj.front_wall_obj
        self.resetParams()

      

    def resetParams(self):
        self.max_dist = 100.0
        self.min_dist = 100.0
        self.max_noise_diff = 100.0
        self.noise_std = 100.0
        self.wall_length_with_noise = 100.0
        self.wall_length_between_first_last_scan = 100.0
        self.wall_scans_diff = 100.0
        self.wall_length_with_noise = 100.0
        self.num_of_wall_scans = 0
        self.num_of_expected_wall_scans=0.0
        self.each_scan_len=0.0
        self.wall_length_diff_no_noise=0.0
        self.wall_length_diff_with_noise=0.0

    def start_test(self):
        self.resetParams()
        print "front_wall_obj.min_idx:{}-----front_wall_obj.max_idx:{}".format(self.sensor_obj.front_wall_obj.min_idx,self.sensor_obj.front_wall_obj.max_idx)
        self.obj_lst = self.sensor_obj.get_scans_in_angle_range(self.sensor_obj.front_wall_obj.min_idx + self.NUM_OF_EXTRA_SCANS_TO_CHECK,
                                                     self.sensor_obj.front_wall_obj.max_idx - self.NUM_OF_EXTRA_SCANS_TO_CHECK)
        


        self.good_objects_lst = []
        self.ranges_lst = []

        num = 0
        for avg_obj in self.obj_lst:
            result  = self.sensor_obj.compare_avg_obj_to_test_obj(avg_obj,self.wall)

            dist = self.sensor_obj.get_straight_line_dist(avg_obj,self.wall)
            diff = abs(dist - self.wall.distance)
            self.sensor_obj.logger.debug(" {:2})   idx: {:<3}   dist: {:.3f}   diff: {:.3f}   std: {:<5}".format(num,avg_obj['idx'], dist, diff, avg_obj['std']))
            if math.isnan(diff) or math.isinf(diff):
                continue
            
            if diff <= config.DISTANCE_ERROR_THRESHOLD:
            # if avg_obj.ok:

                num += 1
                #self.sensor_obj.logger.debug(" {:2})   idx: {:<3}   dist: {:.3f}   diff: {:.3f}   std: {:<5}".format(num,avg_obj['idx'], dist, diff, avg_obj['std']))
                self.good_objects_lst.append(avg_obj)
                self.ranges_lst.append(dist)
            else: # to catch noisy edges
                wall_dist = self.sensor_obj.find_first_good_dist_in_lst(avg_obj['ranges'],self.wall.distance)
                if not wall_dist:
                    continue
                angle = avg_obj['angle']
                dist = math.cos(angle) * wall_dist
                diff = abs(dist - self.wall.distance)
                if diff <= config.DISTANCE_ERROR_THRESHOLD:
                    num += 1
                    self.ranges_lst.append(dist)
                    self.good_objects_lst.append(avg_obj)
                    self.sensor_obj.logger.debug(" {:2})   idx: {:<3}   dist: {:.3f}   diff: {:.3f}   std: {:<5}".format(num,
                                                                                                     avg_obj['idx'],
                                                                                                     dist, diff,
                                                                                                     avg_obj['std']))


        self.sensor_obj.logger.debug("\n")

        if len(self.ranges_lst) < self.MIN_NUM_OF_WALL_SCANS:
            return #couldnt recognize wall

        self.num_of_wall_scans = len(self.ranges_lst)
        self.max_dist = round(max(self.ranges_lst[1:-1]),config.DIGITS_TO_ROUND) #to ignore noise at edges [1:-1]
        self.min_dist = round(min(self.ranges_lst[1:-1]),config.DIGITS_TO_ROUND)

        self.max_noise_diff = round(self.max_dist - self.min_dist,config.DIGITS_TO_ROUND)
        self.noise_std = round(np.std(self.ranges_lst),config.DIGITS_TO_ROUND)

        total_length = 0
        for i in range(1,self.num_of_wall_scans):
            length = self.sensor_obj.calc_dist_between_avg_objects(self.good_objects_lst[i],
                                                          self.good_objects_lst[i-1])
            total_length += length

        self.wall_length_with_noise = round(total_length,config.DIGITS_TO_ROUND)

        self.sensor_obj.logger.debug("")
        first_to_last_dist = self.sensor_obj.calc_dist_between_avg_objects(self.good_objects_lst[-1],
                                                                  self.good_objects_lst[0])

        self.wall_length_between_first_last_scan = round(first_to_last_dist,config.DIGITS_TO_ROUND)

    def analyze_results(self):

        self.get_num_of_expected_scans()

        self.is_successful = True

        self.wall_scans_diff = abs(self.num_of_expected_wall_scans - self.num_of_wall_scans)
        if self.wall_scans_diff > self.NUM_OF_WALL_SCANS_THRESH:
            self.is_successful = False
            self.errors_lst.append(self.ERROR_BIG_WALL_SCANS_DIFF)


        self.wall_length_diff_with_noise = abs(self.wall_length_with_noise - self.wall.length)
        self.wall_length_diff_with_noise = round(self.wall_length_diff_with_noise,config.DIGITS_TO_ROUND)
        if self.wall_length_diff_with_noise > self.WALL_LENGTH_THRESH:
            self.is_successful = False
            self.errors_lst.append(self.ERROR_WALL_LENGTH_NOISE_DIFF_TOO_BIG)

        self.wall_length_diff_no_noise = abs(self.wall_length_between_first_last_scan - self.wall.length)
        self.wall_length_diff_no_noise = round(self.wall_length_diff_no_noise,config.DIGITS_TO_ROUND)
        if self.wall_length_diff_no_noise > self.WALL_LENGTH_THRESH:
            self.is_successful = False
            self.errors_lst.append(self.ERROR_WALL_LENGTH_DIFF_TOO_BIG)


        if self.max_noise_diff > self.WALL_NOISE_THRESH:
            self.is_successful = False
            self.errors_lst.append(self.ERROR_WALL_NOISE_TO_BIG)



    # def generate_output_dictionary(self):
    #
    #     pass
        # self.params_to_print["Wall Scans Difference"] = " {} ( {} / {} )".format(self.wall_scans_diff,
        #                                                                          self.num_of_wall_scans,
        #                                                                          self.num_of_expected_wall_scans)
        #
        # self.params_to_print["Wall Length Difference(With Noise)"] = " {} ( {} / {} )".format(
        #     self.wall_length_diff_with_noise,
        #     self.wall_length_with_noise,
        #     lidar_calib.front_wall_obj.length)
        #
        # self.params_to_print["Wall Length (First and Last scans)"] = " {} ".format(
        #     self.wall_length_between_first_last_scan)
        #
        # self.params_to_print["Wall Noise Difference"] = " {} ( std : {} ) ".format(self.max_noise_diff,

    def get_num_of_expected_scans(self):
        self.each_scan_len = abs(self.wall.distance * math.tan(self.sensor_obj.angle_increment))

        if self.each_scan_len == 0.0:
            self.each_scan_len = 1

        self.num_of_expected_wall_scans = int(self.wall.length / self.each_scan_len) + 1  # hamsa law

        self.each_scan_len = round(self.each_scan_len, config.DIGITS_TO_ROUND)

    def print_test_summary(self):


        print "Num Of successful Wall Scans      : {}".format(self.num_of_wall_scans)
        print "Num Of Expected Wall Scans        : {}".format(self.num_of_expected_wall_scans)
        print "Wall Scans Difference             : {} ( {} )".format(self.wall_scans_diff, self.NUM_OF_WALL_SCANS_THRESH)
        print "Each scan length                  : {}\n".format(self.each_scan_len)

        print "Actual Wall Object Length         : {}".format(self.wall.length)
        print "Wall Length By Scans (No Noise)   : {}".format(self.wall_length_between_first_last_scan)
        print "Wall Length By Scans (With Noise) : {}".format(self.wall_length_with_noise)
        print "Wall Lenght (No Noise) Diff       : {} ( {} ) ".format(self.wall_length_diff_no_noise,self.WALL_LENGTH_THRESH)
        print "Wall Lenght (With Noise) Diff     : {} ( {} )\n".format(self.wall_length_diff_with_noise, self.WALL_LENGTH_THRESH)

        print "Max Distance                      : {}".format(self.max_dist)
        print "Min Distance                      : {}".format(self.min_dist)
        print "Wall Max Noise Difference         : {} ( {} )\n".format(self.max_noise_diff,self.WALL_NOISE_THRESH)
        print "Wall Max Noise STD                : {}".format(self.noise_std)

        # if not self.is_successful:
        #
        #     print "\n\nFailed Tests:"
        #     if not self.wall_length_test_result:
        #         print "  -  Wall Length Test Failed !"
        #     if not self.wall_scans_test_result:
        #         print "  -  Wall Scans Test Failed !"
        #     if not self.wall_noise_test_result:
        #         print "  -  Wall Noise Test Failed !"



        # def wall_scans_test(self):
        #     pas






class Test_RecognizeCylinders(TestClass):

    CYL_RECOGNITION_PERCENT_THRESH = 10
    HORIZONTAL_ANGLE_MAX_THRESH = 4
    HORIZONTAL_ANGLE_MIN_THRESH = -1

    def __init__(self, lidar_calib):

        TestClass.__init__(self,lidar_calib, config.CYLINDER_RECOGNITION_TEST_NAME)

        self.resetParams()    

    def start_test(self):

        self.resetParams()
        for test_cyl in TestCylinder.lst_of_cylinders:

            results_by_idx = self.locate_cyl_object(test_cyl)
            test_cyl.results_by_idx = results_by_idx

    def resetParams(self):
        self.num_of_recognized_cylinders = 0
        TestCylinder.num_of_recognized_cylinders=0
        self.errors_lst=[]
        self.front_angle = 0
        self.back_angle = 0

    def locate_cyl_object(self,test_cyl):

        self.sensor_obj.logger.debug("\n")
        self.sensor_obj.logger.debug("Cyl_ID: {:<3}   Cyl_Name: {:<12}   Angle: {}   Distance: {}\n".format(test_cyl.obj_id,
                                                                                            test_cyl.name,
                                                                                            test_cyl.angle,
                                                                                            test_cyl.distance))
        idx = self.sensor_obj.angle_2_idx(test_cyl.angle)
        idx_lst = helpers.generate_idx_lst(idx,config.ANGLE_IDX_ERROR_THRESH)
        idx_lst = [self.sensor_obj.fix_index_boundary(i) for i in idx_lst]

        results_by_index = []

        for angle_idx in idx_lst:
            avg_obj = self.sensor_obj.avg_scam_results_idx[angle_idx]
            result = self.sensor_obj.compare_avg_obj_to_test_obj(avg_obj, test_cyl)
            result.test_angle = round(self.sensor_obj.scam_msg_min_angle + angle_idx * self.sensor_obj.angle_increment, config.DIGITS_TO_ROUND)
            self.sensor_obj.logger.debug("index:  {:<3}   angle: {}\n"
                         "             avg_range    : {}\n"
                         "             diff         : {}\n"
                         "             percent      : {}\n"
                         "             ok           : {}\n"
                         "             err_msg      : {}\n"
                         "             num_of_zeros : {}\n"
                         "             num_of_nans  : {}\n".format(result.idx, result.test_angle,
                                                                   result.avg_range,
                                                                   result.diff,
                                                                   result.recognition_percent,
                                                                   result.ok,
                                                                   result.err_msg,
                                                                   result.num_of_zeros,
                                                                   result.num_of_nans))

            results_by_index.append(result)

        return  results_by_index


    def analyze_results(self):

        for test_cyl in TestCylinder.lst_of_cylinders:
            test_cyl.analyze_object_results()

        TestCylinder.get_num_of_recognized_cylinders()

        if TestCylinder.num_of_recognized_cylinders == TestCylinder.num_of_cylinders:
            self.is_successful = True

        else:
            for cyl in TestCylinder.lst_of_cylinders:
                if not cyl.recognized:
                    self.errors_lst.append("Did Not Locate '{}' Cylinder".format(cyl.name))

            # lidar_calib.test_getPlacementAngleOffset.stop_test = True # no need to check placement angle

        # Get the horizontal angle front and back
        for cyl in TestCylinder.lst_of_cylinders:
            if cyl.name == config.CYL_TURN_NAME and (config.TEST_MODE != config.TEST_MODE_OFFICE):
                # check the back angle
                if cyl.recognized:
                    self.back_angle=self.getBackAngle(cyl.avg_dist*100)
                else:
                    pass
            elif cyl.name == config.CYL_SMALL_LEFT_NAME:
                # check the front angle
                if cyl.recognized:
                   self.front_angle=self.getFrontAngle(cyl.avg_dist*100)
        self.sensor_obj.log_to_screen("Front Angle            : {}".format(self.front_angle))
        if config.TEST_MODE == config.TEST_MODE_OFFICE:
            return 
        self.sensor_obj.log_to_screen("Back Angle            : {}".format(self.back_angle))
        self.sensor_obj.globalState.back_angle=self.back_angle
        self.sensor_obj.globalState.front_angle=self.front_angle
        angle_dict={}
        angle_dict[config.LIDAR_BACK_ANGLE]=self.back_angle
        angle_dict[config.LIDAR_FRONT_ANGLE]=self.front_angle
        self.sensor_obj.globalState.save_calib_lidar_data_angle(angle_dict)
        
        

        if self.front_angle < self.HORIZONTAL_ANGLE_MAX_THRESH and self.front_angle > self.HORIZONTAL_ANGLE_MIN_THRESH \
            and self.back_angle < self.HORIZONTAL_ANGLE_MAX_THRESH and self.back_angle > self.HORIZONTAL_ANGLE_MIN_THRESH:
            pass
        else:
            self.is_successful = False

    def print_test_summary(self):


        print "Num Of Recognized Cylinders: {}".format(TestCylinder.num_of_recognized_cylinders)
        print "Num of Test Cylinders: {}\n".format(TestCylinder.num_of_cylinders)

        for cylinder in TestCylinder.lst_of_cylinders:

            print "\nCylinder ID: {}     Cylinder Name: {}\n".format(cylinder.obj_id,cylinder.name)
            print "   Recognized : {}\n".format(cylinder.recognized)
            # if cylinder.recognized:
            print "     -  Distance Difference : {}".format(cylinder.distance_diff)
            print "     -  Num Of Indexes      : {} ".format(cylinder.num_of_successful_indexes)
            print "     -  Average STD         : {}".format(cylinder.avg_std)
            print "     -  Aggregated Scans    : {} %".format(cylinder.aggregated_percent)

        print "Back Horizontal Angle: {}\n".format(self.back_angle)
        print "Front Horizontal Angle: {}\n".format(self.front_angle)
        

        #
        
        

    def getBackConversionValue(self,avg_dist):
        print "avg_dist:{}".format(avg_dist)
        #b=(avg_dist*avg_dist-134*134)/10.0
        b=(avg_dist*avg_dist-config.CYL_TURN_ANGLE_DIST*config.CYL_TURN_ANGLE_DIST)/10.0
        print "getBackConversionValue:{}".format(b)
        return b

    def getBackExccedHeight(self,b):
        #h=cmath.sqrt(b+40.2*40.2)-40.2
        h=cmath.sqrt(b+(config.CYL_TURN_ANGLE_DIST*6/20.0)*(config.CYL_TURN_ANGLE_DIST*6/20.0))-config.CYL_TURN_ANGLE_DIST*6/20.0
        print "getExccedHeight:{}".format(h)
        return h

    def getBackAngle(self,avg_dist):
        b=self.getBackConversionValue(avg_dist)
        exccedHeight=self.getBackExccedHeight(b)
        print "back avg_dist:{}".format(avg_dist)
        back_angle_degree=np.arcsin(exccedHeight/avg_dist*1.0)*180/math.pi
        print "Back angle:{}".format(back_angle_degree)
        return back_angle_degree


    def getFrontConversionValue(self,avg_dist):
        print " front avg_dist:{}".format(avg_dist)
        #b=(avg_dist*avg_dist-250*250)/13.0
        b=(avg_dist*avg_dist-config.CYL_SMALL_LEFT_ANGLE_DIST*config.CYL_SMALL_LEFT_ANGLE_DIST)/13.0                                                                                                             
        print "getFrontConversionValue:{}".format(b)
        return b

    def getFrontExccedHeight(self,b):
        h=cmath.sqrt(b+57.7*57.7)-57.7
        exccedHeight=2*h
        print "getExccedHeight:{}".format(exccedHeight)
        return exccedHeight    

    def getFrontAngle(self,avg_dist):
        b=self.getFrontConversionValue(avg_dist)
        exccedHeight=self.getFrontExccedHeight(b)
        front_angle_degree=np.arcsin(exccedHeight/avg_dist*1.0) *180/math.pi
        print "front_angle:{}".format(front_angle_degree)
        return front_angle_degree

class Test_DataErrorsDetection(TestClass):
    ERROR_DATA_TOO_MANY_ERRORS = "Lidar datas Too many check sum errors"
    def __init__(self, lidar_calib):
        TestClass.__init__(self,lidar_calib, config.LIDAR_DATA_STABLE_ERRORS_CHECK)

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

    def detect_Errors_Ydlidar_Scan_File(self):
        with open("{}".format(config.YDLIDAR_SCAN_FILE_PATH)) as f:
            last_lines = f.readlines()[-10:]
            for line in last_lines: 
                if "error" in line:
                    print line
                    self.errors_counter=self.errors_counter+1

    def detect_Ydlidar_CheckSUM_Errors(self):
        command = 'grep "[LIDAR] Check SUM ERROR" ~/logs/ydlidar/ -nra | wc -l'
        check_sum_errors= helpers.get_answer_from_cmd(command)
        return check_sum_errors



    def resetParam(self):
        self.errors_counter=0
        self.scan_times_counter=0

    def start_test(self):
        self.resetParam()



class Test_StableSegmentsPublish(TestClass):

    ERROR_JUMPS_IN_SEGMENTS = "Segments Are Not Sequential"
    def __init__(self, lidar_calib):

        TestClass.__init__(self,lidar_calib, config.STABLE_SEG_PUB_TEST_NAME)


        self.num_of_jumps_in_segments = 0
        self.max_num_of_segments_jumps = 0
        self.problematic_segments_lst = []

    def start_test(self):
        pass #already have scan msg lst



    def analyze_results(self):

        initial_angle = round(self.sensor_obj.scan_msg_lst[0].angle_min,3)
        prev_segment = config.SEGMENTS_MIN_TO_VAL[initial_angle]

        for msg in self.sensor_obj.scan_msg_lst[1:]:

            curr_seg_num = config.SEGMENTS_MIN_TO_VAL[round(msg.angle_min,3)]
            self.check_if_segments_are_consecutive(curr_seg_num,prev_segment)
            prev_segment = curr_seg_num

        if self.num_of_jumps_in_segments == 0:
            self.is_successful = True
        else:
            self.errors_lst.append(self.ERROR_JUMPS_IN_SEGMENTS)
            self.is_successful = False


    def check_if_segments_are_consecutive(self,curr_seg,prev_seg):

        if prev_seg == config.NUM_OF_LIDAR_SEGMENTS -1:
            prev_seg = -1

        # self.sensor_obj.logger.debug("{}".format(curr_seg))

        diff = abs(curr_seg - prev_seg)

        if diff > 1: #jump in seg puc
            if diff > self.max_num_of_segments_jumps:
                self.max_num_of_segments_jumps = diff

            self.num_of_jumps_in_segments += 1

            seg_pub_str = "{} - {}".format(prev_seg,curr_seg)

            self.problematic_segments_lst.append(seg_pub_str)

    def print_test_summary(self):


        print "Num of jumps in segments  : {} / {}\n".format(self.num_of_jumps_in_segments,config.NUM_OF_LIDAR_MSGS_TO_TEST)
        print "Max diff in segments jump : {}\n".format(self.max_num_of_segments_jumps)
        print "Jumps in Segments         : {}".format(repr(self.problematic_segments_lst))



   
