#!/usr/bin/env python
# encoding: utf-8
#


"""
TO - DO

  - fix 30 msgs error
  - test in many frequencies
  - tf from laser to baselink
  -
  -

"""
import matplotlib.pyplot as plt
import warnings
import time
from lidar_tests import *
# from base.sensor_class import SensorBase
from base.test_objects import TestWall
from base.test_objects import DistTestResult
from utils.zmq_subscriber import zmqSubscriber
import sys



class LidarSection(SectionBase):
    MAX_RUN_TIME = 15
    NUM_OF_MSGS_TILL_RUNTIME_THRESH = 10
    MAX_SCAM_RETRIES = 4

    CALIBRATION_NUM_OF_SCAM_MSGS = 20
    ACCEPTABLE_IDX_OFFSET = 20
    DISTANCE_ACCURACY_THRESH = 0.1
    MAX_NUM_OF_NANS = 4
    INTENSITY_THRESH = 8.0
    MIN_GOOD_INDEXES = 5
    MAX_GOOD_INDEXES_OFFSET = 2
    CYL_NOT_FOUND_ERR_MSG = "Cylinder Not Found"
    ERR_TOO_MANY_NANS = "Too Many Nans in relevant scans"
    ERR_TOO_MANY_ZEROS = "Too Many Zeros in relevant scans"

    ERROR_UNSTABLE_SEGMENTS = "Unstable num of lidar messages. Please connect to AC power!"

    def __init__(self):

        super(LidarSection, self).__init__(config.LIDAR_SENSOR_NAME)

        # self.scan_msg_lst = []
        # self.scan_msg_dic_by_val = {}
        # self.scan_msg_dic_by_str = {}

        self.scam_msg_lst = []
        self.scam_msg_dic_by_idx = {}
        self.last_scam_msg = None
        self.scam_retries = 0

        self.avg_scan_results = {}
        self.avg_scam_results_idx = {}

        self.scan_msg_counter = 0
        self.scam_msg_counter = 0

        self.angle_increment = 0
        self.num_of_angles_per_scan = 0

        self.lidar_placement_offset_angle = 0

        self.listener = None

        self.start_time = None
        self.run_time = 0

        self.create_test_objects()
        self.is_calibration =False
       

        # rospy.init_node('lidar_test')

    def create_test_objects(self):

        # self.front_wall_obj = TestWall(distance = 2.0,min_angle = 0.00898,max_angle = 0.21244, segments = [3],length = 0.45)
        #
        # self.front_right_obj = TestCylinder(height = 0.22,angle = 0.58344,segment_num = 4,distance = 2.51)
        # self.back_right_cyl = TestCylinder(height = 0.22, angle = 2.19912, segment_num = 8, distance = 1.84)
        # self.front_left_cyl  = TestCylinder(height = 0.22, angle = 5.59802, segment_num = 1, distance = 2.54)
        # # self.back_left_obj = TestCylinder(height = 0.22,angle = -2.363675,segment_num = 2,distance = 1.99)

        self.test_distanceFromWall = Test_DistanceFromWall(self)
        #self.test_noiseNearWall = Test_NoiseNearWall(self)
        #self.test_recognizeCylinders = Test_RecognizeCylinders(self)
        self.test_lidar_data_erros_detection = Test_DataErrorsDetection(self)
        # self.test_getPlacementAngleOffset = Test_GetPlacementAngleOffset()
        # self.test_stableSegmentPublish = Test_StableSegmentsPublish(self)

    def run(self):
        if self.lidar_type == config.LIDAR_TYPE_BLUESEA_50C:
            self.start_test()
        else:
            self.start_calibration()

        # if self.globalState.get_test_result(self.sensor_name, False) == config.TEST_RESULT_UNKNOWN \
        #         or self.globalState.get_test_result(self.sensor_name, False) == config.TEST_RESULT_FAILED:
        #     self.start_calibration()
        # else:
        #     self.start_test()

        # print 'thread finished'

    def start_test(self):
        # subscribe to the corresponding topics
        # self.scan_msg_lst = []
        # self.scan_msg_dic_by_val = {}
        # self.scan_msg_dic_by_str = {}
        self.section_status = config.SECTION_TESTING
        self.resetParams()
        self.scam_msg_lst = []
        self.scam_msg_dic_by_idx = {}
        self.last_scam_msg = None
        self.scam_retries = 0

        self.avg_scan_results = {}
        self.avg_scam_results_idx = {}

        self.scan_msg_counter = 0
        self.scam_msg_counter = 0

        self.angle_increment = 0
        self.num_of_angles_per_scan = 0

        self.lidar_placement_offset_angle = 0

        self.listener = None

        # self.start_time = None
        self.run_time = 0

        self.section_status = config.SECTION_TESTING
        self.log_to_screen("START LIDAR TEST")

        

        print "\nReading Messages...Please Wait...\n"
        self.section_status = config.SECTION_TESTING
        self.log_to_screen("\nReading Messages...Please Wait...\n")
        self.start_time = time.time()
        self.scam_sub = zmqSubscriber(
            config.SCAM_TOPIC, LaserScan, self.scam__callback)

        self.scam_msg_min_angle = 0

    def scam__callback(self, msg):

        self.last_scam_msg = msg

        if self.scam_retries == self.MAX_SCAM_RETRIES:
            self.MAX_RUN_TIME = 20
            config.NUM_OF_LIDAR_MSGS_TO_TEST = 10
            # raise Exception(self.ERROR_UNSTABLE_SEGMENTS)

        self.check_exceeded_time()

        if self.num_of_angles_per_scan == 0:
            self.num_of_angles_per_scan = len(msg.ranges)
            self.scam_msg_min_angle = msg.angle_min
            print "num_of_angles per scan : {} min_angle:{}".format(len(msg.ranges),self.scam_msg_min_angle)


        # document only same frequency

        print "[{:<2} / {:<3}] - {}".format(self.scam_msg_counter,
                                            config.NUM_OF_LIDAR_MSGS_TO_TEST, len(msg.ranges))
        #print "current len(msg.ranges):{}--num_of_angles_per_scan:{}".format(len(msg.ranges),self.num_of_angles_per_scan)
        if len(msg.ranges) != self.num_of_angles_per_scan:
            #print "msg size 不相等，不添加到容器"
            return
        
        if self.scam_msg_counter < config.NUM_OF_LIDAR_MSGS_TO_TEST:

            self.scam_msg_lst.append(msg)

            self.scam_msg_counter += 1

        else:
            self.log_to_screen(
                "Num of msgs exceeded, stop subscribing and start test")
            # stop subscribing
            # self.scan_sub.unregister()
            self.scam_sub.unregister()
            # start analyze
            self.analyze_messages()


            #we can show the test result image here
            self.showTestResultImage()
            #self.end_test()


    def showTestResultImage(self):
        x = []
        y = []

        for idx in self.scam_msg_dic_by_idx.keys():
            avg_range=self.avg_scam_results_idx[idx]["avg"]
            angle=self.avg_scam_results_idx[idx]["angle"]

            #print "idx:{} angle:{}\n".format(idx,angle)
            if avg_range ==0:
                lidar_y = 0
                lidar_x = 0
            else:
                lidar_y=math.cos(angle)*avg_range
                lidar_x=math.sin(angle)*avg_range

            x.append(lidar_x)
            y.append(lidar_y)   
        plt.xlim((-6, 6))
        plt.ylim((-6, 6))
        plt.xlabel('lidar_x')
        plt.ylabel('lidar_y')
        
        #Set the origin of the axes to (0,0)
        ax = plt.gca()    # 得到图像的Axes对象
        ax.spines['right'].set_color('none')   # 将图像右边的轴设为透明
        ax.spines['top'].set_color('none')     # 将图像上面的轴设为透明
        ax.xaxis.set_ticks_position('bottom')    # 将x轴刻度设在下面的坐标轴上
        ax.yaxis.set_ticks_position('left')         # 将y轴刻度设在左边的坐标轴上
        ax.spines['bottom'].set_position(('data', 0))   # 将两个坐标轴的位置设在数据点原点
        ax.spines['left'].set_position(('data', 0))

        plt.scatter(x,y)
        #plt.savefig('lidar.png',dpi=1500)
        plt.show()


    def analyze_messages(self):
        self.update_parameters_according_to_results()

        self.oraganize_msgs_data_into_dict()

        self.calc_avg_scam_results()

        self.run_all_tests()

        self.print_sensor_results()

        self.write_summary_log_to_file()

        self.logger.create_log_backup()

        self.finish_sensor_test()

        self.end_test()

    def angle_2_idx(self, angle):
        # if self.lidar_type == config.LIDAR_TYPE_BLUESEA_50C:
        #     idx = (angle -self.scam_msg_min_angle)/ self.angle_increment

        idx = int((angle - self.scam_msg_min_angle)/ self.angle_increment)
        new_idx = self.normalize_index_to_overcome_offsets(idx)
        return idx

    def get_straight_line_dist(self, avg_obj, test_object):

        angle = avg_obj['angle']
        idx = avg_obj['idx']
        dist_from_obj = avg_obj['avg']
        # dist_from_point = self.avg_scam_results_idx[idx]['avg']
        line_dist = math.cos(angle) * dist_from_obj
        return line_dist

    def get_scans_in_angle_range(self, min_idx, max_idx):

        scan_lst = []
        print "get_scans_in_angle_range:min_idx {} ----max_idx:{}".format(min_idx,max_idx)
        # if self.lidar_type ==config.LIDAR_TYPE_BLUESEA_50C:
        #     idx_lst = range(min_idx, max_idx)
        #     for idx in idx_lst:
        #         scan_lst.append(self.avg_scam_results_idx[idx])
        #     return scan_lst
        
        #first_idx = - (self.num_of_angles_per_scan - max_idx)
        idx_lst = range(max_idx, self.num_of_angles_per_scan)
        print "wall idx_lst:{}".format(idx_lst)
        for idx in idx_lst:
            normalized_idx = self.fix_index_boundary(idx)
            print "wall normalized_idx:{}".format(normalized_idx)
            scan_lst.append(self.avg_scam_results_idx[normalized_idx])

        idx_lst = range(0, min_idx)
        print "wall idx_lst:{}".format(idx_lst)
        for idx in idx_lst:
            normalized_idx = self.fix_index_boundary(idx)
            print "wall normalized_idx:{}".format(normalized_idx)
            scan_lst.append(self.avg_scam_results_idx[normalized_idx])
        
        print "wall scan_lst:{}".format(scan_lst)

        return scan_lst

    def find_first_good_dist_in_lst(self, lst, desired_dist):

        for dist in lst:
            diff = abs(dist - desired_dist)
            if diff <= config.MIN_DIST_FROM_OTHER_OBJECTS:
                return round(dist, config.DIGITS_TO_ROUND)

        return None

    def calc_dist_between_avg_objects(self, avg_obj_2, avg_obj_1):
        wall_dist = self.front_wall_obj.distance
        idx_1 = avg_obj_1['idx']
        idx_2 = avg_obj_2['idx']
        angle_1 = avg_obj_1['angle']
        angle_2 = avg_obj_2['angle']
        dist1 = self.avg_scam_results_idx[idx_1]['avg']
        dist2 = self.avg_scam_results_idx[idx_2]['avg']

        if idx_2 == idx_1:
            self.logger.debug("Same index! {}".format(idx_1))
            return 0

        if abs(dist1 - wall_dist) > config.DISTANCE_ERROR_THRESHOLD:
            dist1 = self.find_first_good_dist_in_lst(
                self.avg_scam_results_idx[idx_1]['ranges'], wall_dist)
        if abs(dist2 - wall_dist) > config.DISTANCE_ERROR_THRESHOLD:
            dist2 = self.find_first_good_dist_in_lst(
                self.avg_scam_results_idx[idx_2]['ranges'], wall_dist)

        dist_between_angles = math.sqrt(
            dist1 * dist1 + dist2 * dist2 - 2 * dist1 * dist2 * math.cos(abs(angle_2 - angle_1)))

        rounded_dist = round(dist_between_angles, 4)

        self.logger.debug(
            "[{:<3}] - [{:<3}] ( {:<5} - {:<5} ) :  {}".format(idx_1, idx_2, dist1, dist2, rounded_dist))

        return dist_between_angles

    # -----------------------------------------------------------------------------------------------
    # Functions
    # -----------------------------------------------------------------------------------------------

    # def check_objects_allignment(self):
    #
    #     test1 = helpers.calc_degrees_between_two_objects(self.front_left_obj,self.back_right_obj)
    #     test2 = helpers.calc_degrees_between_two_objects(self.front_right_obj, self.back_left_obj)
    #
    #     if not 178 < test1 < 182:
    #         return False
    #     if not 178 < test2 < 182:
    #         return False
    #
    #     return True

    def normalize_index_to_overcome_offsets(self, idx):

        new_idx = idx + self.idx_offset

        if new_idx >= self.num_of_angles_per_scan:
            new_idx -= self.num_of_angles_per_scan

        if new_idx < 0:
            new_idx += self.num_of_angles_per_scan

        return new_idx

    def fix_index_boundary(self, angle_idx):

        if angle_idx < 0:
            angle_idx += self.num_of_angles_per_scan
        if angle_idx >= self.num_of_angles_per_scan:
            angle_idx -= self.num_of_angles_per_scan

        return angle_idx

    def check_exceeded_time(self):
        runtime = time.time() - self.start_time
        print "runtime:{} time.time():{} start_time:{}".format(runtime,time.time(),self.start_time)

        if self.lidar_type == config.LIDAR_TYPE_BLUESEA_50C:
            if (runtime > 30 and self.scam_msg_counter < 5 ):
                if self.scam_msg_lst:
                    self.num_of_angles_per_scan = len(self.last_scam_msg.ranges)
                else:
                    return

                self.scam_msg_lst = []
                self.scam_msg_counter = 0

                self.start_time = time.time()

                print "\nRestarting Msg Data Base..."
                print "\nnum_of_angles per scan : {}".format(
                    self.num_of_angles_per_scan)
                self.scam_retries += 1

                sleep(1)
        else:
            if (runtime > self.MAX_RUN_TIME and self.scam_msg_counter < self.NUM_OF_MSGS_TILL_RUNTIME_THRESH) or \
                    runtime > self.MAX_RUN_TIME * 2 and self.scam_msg_counter < self.NUM_OF_MSGS_TILL_RUNTIME_THRESH * 2:

                if self.scam_msg_lst:
                    self.num_of_angles_per_scan = len(self.last_scam_msg.ranges)
                else:
                    return

                self.scam_msg_lst = []
                self.scam_msg_counter = 0

                self.start_time = time.time()

                print "\nRestarting Msg Data Base..."
                print "\nnum_of_angles per scan : {}".format(
                    self.num_of_angles_per_scan)
                self.scam_retries += 1

                sleep(1)

    def oraganize_msgs_data_into_dict(self):    
        for msg in self.scam_msg_lst:
            """
            reverse list to overcome counter_clockwise
            publishing of ranges
            """
            for idx, range in enumerate(reversed(msg.ranges)):

                #angle = self.angle_increment * idx
                #new_angle = helpers.normalize_angle(angle)
                new_index = self.normalize_index_to_overcome_offsets(idx)
                #print "idx:{}  new_index:{}".format(idx,new_index)

                if new_index not in self.scam_msg_dic_by_idx:
                    self.scam_msg_dic_by_idx[new_index] = []
                self.scam_msg_dic_by_idx[new_index].append(range)

                # if new_angle not in self.scam_msg_dic_by_angle:
                #     self.scam_msg_dic_by_angle[new_angle] = []
                # self.scam_msg_dic_by_angle[new_angle].append(range)

        

    # def calc_avg_scan_results_angles(self):
    #
    #     for angle,values in self.scam_msg_dic_by_angle.items():
    #
    #         with warnings.catch_warnings():
    #             warnings.simplefilter("ignore", category=RuntimeWarning)
    #
    #             num_of_zeros = values.count(0.0)
    #             num_of_nans = sum(np.isnan(values))
    #             nonZeroValues = filter(lambda x:x != 0.0,values)
    #             avg_val = np.nanmean(nonZeroValues)
    #             std_val = np.nanstd(nonZeroValues)
    #             idx = self.angle_2_idx(angle)
    #
    #             self.avg_scam_results_angle[angle] = {"avg":round(avg_val,3),
    #                                           "std":round(std_val,3),
    #                                           "num_of_zeros": num_of_zeros,
    #                                           "num_of_nans":num_of_nans,
    #                                           "num_of_msgs": len(values),
    #                                           "idx": self.normalize_index_to_overcome_offsets(idx)
    #                                           }

    def calc_avg_scam_results(self):

        for idx, values in self.scam_msg_dic_by_idx.items():
            with warnings.catch_warnings():
                warnings.simplefilter("ignore", category=RuntimeWarning)

                num_of_zeros = values.count(0.0)
                num_of_nans = sum(np.isnan(values))
                num_of_nans += sum(np.isinf(values))
                nonZeroValues = filter(lambda x: x != 0.0, values)
                avg_val = np.nanmean(nonZeroValues)
                std_val = np.nanstd(nonZeroValues)
                if self.lidar_type == config.LIDAR_TYPE_BLUESEA_50C:
                    angle = self.scam_msg_min_angle + self.angle_increment * idx
                else:
                    angle = helpers.normalize_angle(self.scam_msg_min_angle + self.angle_increment * idx)
                
                #print "idx:{}----angle:{}---avg_val：{}".format(idx,angle,avg_val,avg_val)


                self.avg_scam_results_idx[idx] = {"avg": round(avg_val, config.DIGITS_TO_ROUND),
                                                  "std": round(std_val, config.DIGITS_TO_ROUND),
                                                  "num_of_zeros": num_of_zeros,
                                                  "num_of_nans": num_of_nans,
                                                  "num_of_msgs": len(values),
                                                  "angle": angle,
                                                  "idx": idx,
                                                  "ranges": values
                                                  }

    def update_parameters_according_to_results(self):
        if self.lidar_type == config.LIDAR_TYPE_BLUESEA_50C:
            self.angle_increment = -(config.CONST_2_PI_RAD / self.num_of_angles_per_scan)
        else:
            self.angle_increment = config.CONST_2_PI_RAD / self.num_of_angles_per_scan
        
        self.logger.debug("angle_increment: {}".format(
            round(self.angle_increment, config.DIGITS_TO_ROUND)))

        self.idx_offset = int(
            -self.globalState.new_tf_dic["base_laser_yaw"] / self.angle_increment)
        self.logger.debug("idx_offset: {}".format(self.idx_offset))

        # if self.lidar_type == config.LIDAR_TYPE_BLUESEA_50C:
        #     min_angle = self.front_wall_obj.max_angle
        #     max_angle = - self.front_wall_obj.max_angle
        #     self.front_wall_obj.min_idx = self.angle_2_idx(min_angle)
        #     self.front_wall_obj.max_idx = self.angle_2_idx(max_angle)
        #     return
            
        self.front_wall_obj.min_idx = self.angle_2_idx(
            self.front_wall_obj.min_angle)
        self.logger.debug("wall_min_idx: {}".format(
            self.front_wall_obj.min_idx))

        self.front_wall_obj.max_idx = self.angle_2_idx(
            self.front_wall_obj.max_angle)
        self.logger.debug("wall_max_idx: {}".format(
            self.front_wall_obj.max_idx))

    # def get_angle_increment_from_results(self):
    #
    #     num_of_diff_angles = 0
    #
    #     for idx,item in self.avg_scam_results.items():
    #         len = item['num_of_msgs']
    #         if len == config.NUM_OF_LIDAR_MSGS_TO_TEST:
    #             num_of_diff_angles += 1
    #
    #     self.angle_increment = math.radians(360) / float(num_of_diff_angles)

    def compare_avg_obj_to_test_obj(self, avg_obj, test_obj):
        result = DistTestResult()
        if math.isinf(avg_obj['avg']) or math.isnan(avg_obj['avg']):  # inf or nan
                result.err_msg = result.ERROR_NAN_AVG
        elif avg_obj == None:
            result.err_msg = result.ERROR_ZERO_AVG

        elif abs(test_obj.distance - avg_obj['avg']) > config.DISTANCE_ERROR_THRESHOLD:
            result.err_msg = result.ERROR_DIST_DIFF_TOO_BIG
            if abs(test_obj.distance - avg_obj['avg']) > config.MIN_DIST_FROM_OTHER_OBJECTS:
                result.err_msg = result.ERROR_OBJECT_TOO_FAR

        elif avg_obj['std'] > config.STD_ERROR_THRESH:
            result.err_msg = result.ERROR_STD_TOO_BIG

        elif avg_obj['num_of_msgs'] != config.NUM_OF_LIDAR_MSGS_TO_TEST:
            result.err_msg = result.ERROR_UNSTABLE_ANGLE

        elif avg_obj['num_of_nans'] > config.MAX_NAN_OR_ZEROS_MSGS:
            result.err_msg = result.ERROR_TOO_MANY_NANS

        elif avg_obj['num_of_zeros'] > config.MAX_NAN_OR_ZEROS_MSGS:
            result.err_msg = result.ERROR_TOO_MANY_ZEROS

        else:
            result.ok = True

        if config.TEST_MODE == config.TEST_MODE_OFFICE and test_obj.name == config.CYL_TURN_NAME:
            pass
        elif (test_obj.name == config.CYL_TURN_NAME or test_obj.name == config.CYL_SMALL_LEFT_NAME) and abs(
                test_obj.distance - avg_obj['avg']) > config.CYL_TURN_SMALL_LEFT_DISTANCE_ERROR_THRESHOLD:
            result.err_msg = result.ERROR_DIST_DIFF_TOO_BIG
            result.ok = False
        elif (test_obj.name == config.CYL_TURN_NAME or test_obj.name == config.CYL_SMALL_LEFT_NAME) and (
                not math.isnan(avg_obj['avg'])) and (not math.isinf(avg_obj['avg'])):
            result.err_msg = ""
            result.ok = True

        result.num_of_nans = avg_obj['num_of_nans']
        result.num_of_zeros = avg_obj['num_of_zeros']
        result.original_distance = test_obj.distance
        result.avg_range = avg_obj['avg']
        # print "avg_range:{}".format(result.avg_range)
        result.diff = abs(test_obj.distance - result.avg_range)
        result.avg_obj = avg_obj
        result.idx = avg_obj['idx']
        result.angle = avg_obj['angle']  # * self.angle_increment

        if test_obj.name == config.CYL_SMALL_LEFT_NAME:
            # print "before small left result:{}-{}".format(result.avg_range,result.ok)
            pass
        if ((config.TEST_MODE != config.TEST_MODE_OFFICE) and test_obj.name == config.CYL_TURN_NAME) or test_obj.name == config.CYL_SMALL_LEFT_NAME:
            result.recognition_percent = result.calc_recognition_percent_Turn_Small_left(
                test_obj.distance)
        else:
            result.recognition_percent = result.calc_recognition_percent(
                test_obj.distance)

        if test_obj.name == config.CYL_SMALL_LEFT_NAME:
            print "after small left result:{}-{}".format(
                result.avg_range, result.ok)
        # consider cylinders that are recognized as OK
        if result.recognition_percent >= config.CYL_RECOGNITION_PERCENT_THRESH:
            if not test_obj.isWall:
                result.ok = True

        return result

    def serialize_object_to_file(self):

        output_file = open(self.pickle_file, "wb+")
        pickle.dump(self, output_file)
        output_file.close()

    def write_summary_log_to_file(self):

        orig_stdout = sys.stdout
        summary_file = open(self.summary_file, "w+")
        sys.stdout = summary_file

        for test in TestClass.lst_of_all_tests:
            test.print_test_results()
            test.print_test_summary()
            summary_file.write("\n\n")
        sys.stdout = orig_stdout

        print "\nSaved tests summary file to : \n     '{}'".format(
            self.summary_file)

    def check_if_need_to_re_calibrated(self):

        ans = False

        if self.test_distanceFromWall.mid_angle_diff > self.test_distanceFromWall.MID_ANGLE_OFFSET_DIFF_THRESH:
            ans = True

        return ans

    def print_calibration_params(self):

        print "     -  Angle Offset : {} Rad\n\n".format(
            self.globalState.new_tf_dic["base_laser_yaw"])

    # -----------------calibration-----------------------

    def start_calibration(self):
        self.resetParams()

        self.section_status = config.SECTION_CALIBRATING
        self.log_to_screen("Start Lidar Calibration")
        if not self.roboxHelper.check_lidar_speed():
            self.log_to_screen("lidar rpm seting failed")
            self.end_test()
            return
            

        # start calibration
        self.scam_msg_lst = []
        self.actual_idx = 0
        self.actual_angle = 0.0

        self.num_of_good_indexes = 0
        self.num_of_nans_in_good_indexes = 0
        self.num_of_zeros_in_good_indexes = 0
        self.good_indexes_first = 0
        self.good_indexes_last = 0

        self.err_msg = ''
        self.calib_successful = False
        self.scam_sub = zmqSubscriber(
            config.SCAM_TOPIC, LaserScan, self.calibration_scam__callback)

        self.log_to_screen("reading Lidar messages")

    def calibration_scam__callback(self, msg):

        print "in scam - {}".format(msg.header.seq)

        if len(self.scam_msg_lst) == self.CALIBRATION_NUM_OF_SCAM_MSGS:
            # rospy.signal_shutdown("Finished Reading Msgs")
            self.scam_sub.unregister()
            self.calibration_calibrate_with_messages()
            print "finished calibration"

            # calibration should followed by test to verify the calibration result
            if self.calib_successful:
                # calibrated, well done, start testing automatically
                self.section_status = config.SECTION_CALIBRATE_END
                self.log_to_screen(self.calibration_text_result())
                self.start_test()
            else:
                # notify user about the failed calibration
                self.section_status = config.SECTION_END
                self.log_to_screen(self.calibration_text_result())
            return

        self.scam_msg_lst.append(msg)

    def calibration_calibrate_with_messages(self):
        cur_laser_yaw = - self.globalState.new_tf_dic["base_laser_yaw"]
        calibration_cyl = TestCylinder(
            name="Calibration_Cyl", height=0.22, angle=0.0, distance=3.0)

        for iteration, msg in enumerate(self.scam_msg_lst):

            last_message = msg

            if not last_message:
                raise Exception("Error getting scam msgs!")

            ranges = last_message.ranges
            angle_increment = last_message.angle_increment
            idx_offset = int(cur_laser_yaw / angle_increment)
            idx_lst = helpers.generate_idx_lst(
                idx_offset, self.ACCEPTABLE_IDX_OFFSET)

            print "\nIteration Num : {}    idx_offset : {} \n".format(
                iteration + 1, idx_offset)
            self.log_to_screen("\nIteration Num : {}    idx_offset : {} \n".format(
                iteration + 1, idx_offset))

            good_indexes = []
            nans_lst = []
            zeros_lst = []

            for idx in idx_lst:

                curr_range = round(ranges[idx], 4)
                actual_angle = round(idx * angle_increment, 3)
                diff = round(
                    abs(curr_range - calibration_cyl.distance), config.DIGITS_TO_ROUND)

                print "   Idx: {:<3}     angle: {:<5}     range: {:<5}     diff: {:<5}     consecutive: {:<5}".format(
                    idx, actual_angle, curr_range, diff, len(good_indexes))
                self.log_to_screen(
                    "   Idx: {:<3}     angle: {:<5}     range: {:<5}     diff: {:<5}     consecutive: {:<5}".format(idx,
                                                                                                                    actual_angle,
                                                                                                                    curr_range,
                                                                                                                    diff,
                                                                                                                    len(
                                                                                                                        good_indexes)))
                if math.isnan(curr_range) or math.isinf(curr_range):  # case of nans,inf
                    nans_lst.append(idx)
                    continue

                if curr_range == 0.0:  # case of zero
                    zeros_lst.append(idx)
                    continue

                if diff <= self.DISTANCE_ACCURACY_THRESH:
                    if not good_indexes:  # start counting from current idx
                        good_indexes.append((idx, diff, curr_range))
                    else:  # continue counting to check if this is the box
                        idx_diff = idx - good_indexes[-1][0]

                        # in case of idx 1 vs. index 384(full scan) for example
                        if idx_diff < 0:
                            idx_diff += len(ranges)

                        if idx_diff <= self.MAX_GOOD_INDEXES_OFFSET:  # probably still the same object
                            good_indexes.append((idx, diff, curr_range))
                        else:  # idx is not consecutive, probably new object
                            if len(
                                    good_indexes) > self.MIN_GOOD_INDEXES:  # maybe we already have our object, dont reset
                                locked = True
                                continue
                            else:
                                # this is not the box yet, reset and keep searching
                                good_indexes = []

            sleep(0.5)
            iteration += 1
            print "Good Indexes: ", len(good_indexes)
            self.log_to_screen("Good Indexes: {}".format(len(good_indexes)))
            if len(good_indexes) < self.MIN_GOOD_INDEXES:
                continue
                # calibration failed

            if good_indexes:

                self.num_of_good_indexes = len(good_indexes)
                self.good_indexes_first = good_indexes[0][0]
                self.good_indexes_last = good_indexes[-1][0]

                for idx in nans_lst:
                    if idx > self.good_indexes_first and idx < self.good_indexes_last:
                        self.num_of_nans_in_good_indexes += 1
                for idx in zeros_lst:
                    if idx > self.good_indexes_first and idx < self.good_indexes_last:
                        self.num_of_zeros_in_good_indexes += 1

                if self.num_of_nans_in_good_indexes > self.MAX_NUM_OF_NANS:
                    print "\n{}\n".format(self.ERR_TOO_MANY_NANS)
                    continue

                if self.num_of_zeros_in_good_indexes > self.MAX_NUM_OF_NANS:
                    print "\n{}\n".format(self.ERR_TOO_MANY_ZEROS)
                    continue

                if self.good_indexes_first == idx_lst[0]:
                    print "\nOBJECT IS NOT FULLY SEEN to the left\n"
                    continue
                if self.good_indexes_first == idx_lst[-1]:
                    print "\nOBJECT IS NOT FULLY SEEN to the right\n"
                    continue

                mid_data = good_indexes[
                    (len(good_indexes) + self.num_of_nans_in_good_indexes + self.num_of_zeros_in_good_indexes) / 2]
                self.actual_idx = mid_data[0]
                self.actual_angle = round(
                    self.actual_idx * angle_increment, config.DIGITS_TO_ROUND)
                self.range_diff = mid_data[1]
                self.calib_range = mid_data[2]
                self.angle_inc_of_good_scan = angle_increment
                self.num_of_scans = len(ranges)
                break
        '''
            if not self.actual_idx:
    
                self.err_msg = self.CYL_NOT_FOUND_ERR_MSG
                return
        '''

        self.angle_diff = round(
            abs(cur_laser_yaw - self.actual_angle), config.DIGITS_TO_ROUND)

        self.calib_successful = True
        self.globalState.new_tf_dic["base_laser_yaw"] = -self.actual_angle

    def calibration_text_result(self):
        s = "\n" + "-" * config.NUM_OF_DASHES + "\n"

        s += "\n\nLidar Calibration Results:\n\n"
        if not self.calib_successful:

            s += "   Lidar Calibration Failed!!\n\n      -  {}\n".format(
                self.err_msg)

        else:

            s += "   Calibration Distance  : {}\n".format(self.calib_range)
            s += "   Calibration dist diff : {}\n".format(self.range_diff)
            if config.CALIBRATE_WITH_INTENSITIES:
                s += "   Default Intensity     : {}\n".format(
                    self.DEFAULT_INTENSITY)
                s += "   Calibration Intensity : {}\n".format(
                    self.calib_intensity)
                s += "   Intensity diff        : {}\n".format(
                    self.intensity_diff)

            s += "   Num of Good indexes   : {}\n".format(
                self.num_of_good_indexes)
            s += "   First Index           : {}\n".format(
                self.good_indexes_first)
            s += "   Last Index            : {}\n".format(
                self.good_indexes_last)
            s += "   Num of Nans           : {}\n".format(
                self.num_of_nans_in_good_indexes)
            s += "   Num of Zeros          : {}\n".format(
                self.num_of_zeros_in_good_indexes)
            s += "   Angle Increment       : {:.5f}\n".format(
                self.angle_inc_of_good_scan)
            s += "   Index Offset          : {}\n".format(self.actual_idx)
            s += "   Num Of Lidar Scans    : {}\n".format(self.num_of_scans)
            s += "   Original Angle Offset : {}\n".format(
                self.globalState.old_tf_dic["base_laser_yaw"])
            s += "   New Angle Offset      : {}\n".format(
                self.globalState.new_tf_dic["base_laser_yaw"])
            s += "   Angle difference      : {}\n".format(self.angle_diff)

            s += "\n\nLidar Calibrated Successfully :) \n\n"
        return s
