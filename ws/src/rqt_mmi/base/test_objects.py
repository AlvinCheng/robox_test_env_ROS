
import math
import numpy as np
import pickle



from utils import helpers, config



class TestClass: # parent class

    lst_of_all_tests = []

    def __init__(self,sensor_obj,test_name):

        self.test_name = test_name
        self.pickle_file = sensor_obj.pickle_folder + self.test_name
        self.test_id = len(self.lst_of_all_tests) + 1
        self.is_successful = False
        self.params_to_print = {}
        self.errors_lst = []
        self.lst_of_all_tests.append(self)
        self.stop_test = False
        self.sensor_obj = sensor_obj

        sensor_obj.lst_of_sensor_tests.append(self)

    def print_start_test(self):

        print "\n\n" + "-" * 50
        print "Starting Test  {}  -  {}".format(self.test_id,self.test_name)
        print "-" * 50 + "\n\n"
        self.sensor_obj.log_to_screen("Starting Test  {}  -  {}".format(self.test_id,self.test_name)) 

    def print_test_results(self):

        print "\n\n" + "-" * 50
        print "Test Number: {}".format(self.test_id)
        print "Test Name: {}\n".format(self.test_name)

        if self.is_successful:
            print "Test Result:  SUCCESS"
        else:
            print "Test Result:  FAIL"

        print "-" * 50

    def send_test_result_to_ui(self):
        if self.is_successful:
            result = "SUCCESS"
        else:
            result = "FAILED"
        s = "-" * 50 + """\n
        Test Number: {}
        Test Name: {}

        Test Result:  {}

        """.format(self.test_id, self.test_name, result)
        self.sensor_obj.log_to_screen(s)

        if not self.is_successful:
            self.sensor_obj.log_to_screen("\nFailure Messeges:\n")
            for err in self.errors_lst:
                self.sensor_obj.log_to_screen(err)
                self.sensor_obj.log_to_screen("\n")

            
        

    def print_errors_lst(self):

        if self.errors_lst:

            print "\n\nFailure Messeges:\n"

            for err in self.errors_lst:
                print " - {}".format(err)

    def serialize_object_to_file(self):

        output_file = open(self.pickle_file + "[pickle]", "wb+")
        pickle.dump(self, output_file)
        output_file.close()

    # def output_all_data_to_file(self):
    #
    #     helpers.write(self.__dict__,self.output_file)

    def print_test_summary(self):
        pass

class TestObject():

    lst_of_test_objects = []

    def __init__(self):

        self.obj_id = len(self.lst_of_test_objects)
        self.distance = 0

        self.results_by_idx = []
        self.recognized = False
        self.aggregated_percent = 0
        self.num_of_successful_indexes = 0
        self.num_of_recognized_indexes = 0
        self.tested_indexes = []
        self.successful_indexes = []
        self.recongnized_indexes = []
        self.avg_dist = 0
        self.avg_std = 0
        self.total_num_of_zeros = 0
        self.total_num_of_nans = 0
        self.total_avg = 0
        self.distance_diff = 0
        self.isWall = False
        self.lst_of_test_objects.append(self)


    def get_total_values(self):

        total_ranges_lst = []
        for result in self.results_by_idx:

            if result.recognition_percent > config.CYL_RECOGNITION_PERCENT_THRESH:
                total_ranges_lst += result.avg_obj['ranges']
                self.total_num_of_nans += result.num_of_nans
                self.total_num_of_zeros += result.num_of_zeros


    def get_num_of_successful_indexes(self):
        self.successful_indexes = []
        self.num_of_successful_indexes = 0
        for result in self.results_by_idx:
            if result.ok:
                self.num_of_successful_indexes += 1
                self.successful_indexes.append(result.idx)


    def get_avg_dist_from_obj(self):

        ranges_lst = []

        for result in self.results_by_idx:

            if result.ok:
                ranges_lst += result.recognition_ranges

            elif result.recognition_percent > 0:
                ranges_lst += result.recognition_ranges

        if not ranges_lst:
            self.avg_dist = 0.0
            self.avg_std = 0.0
            return

        self.avg_dist = round(np.nanmean(ranges_lst),config.DIGITS_TO_ROUND)
        self.avg_std = round(np.nanstd(ranges_lst),config.DIGITS_TO_ROUND)


    def get_distance_diff(self):

        self.distance_diff = round(abs(self.avg_dist - self.distance),config.DIGITS_TO_ROUND)


    def is_recognized(self):

        if self.num_of_successful_indexes > 0:
            self.recognized = True
            return True

        elif self.aggregated_percent >= config.CYL_RECOGNITION_PERCENT_THRESH:
            self.recognized = True
            return True

        return False

    def get_first_successful_index(self):

        return self.successful_indexes[0]


    def aggregate_recognition_percent(self):

        for res in self.results_by_idx:
            percent = res.recognition_percent
            self.aggregated_percent += percent


    def analyze_object_results(self):

        self.get_avg_dist_from_obj()
        self.get_distance_diff()
        self.aggregate_recognition_percent()
        self.get_num_of_successful_indexes()
        self.is_recognized()



class TestCylinder(TestObject):

    lst_of_cylinders = []
    num_of_cylinders = 0
    num_of_recognized_cylinders = 0

    def __init__(self,name,height = 0,angle = None,distance = 0):

        TestObject.__init__(self)

        self.name = name
        self.height = height
        self.angle = angle
        self.distance = distance
        # self.segment_num = segment_num


            #ignore this cylinder in testing, need to change this patch
        if name == "Calibration_Cyl" or name == "Calibration_Box" or name == config.CYL_SMALL_GROUND_NAME:
            return

        TestCylinder.lst_of_cylinders.append(self)
        TestCylinder.num_of_cylinders += 1




    # def find_segment(self):
    #
    #     lst_of_vals = sorted(config.SEGMENTS_MIN_TO_VAL.keys())
    #     for idx,val in enumerate(lst_of_vals):
    #         if self.angle > lst_of_vals[idx] and self.angle < lst_of_vals[idx+1]:
    #             self.segment_val = lst_of_vals[idx]

    @staticmethod
    def get_num_of_recognized_cylinders():

        for cylinder in TestCylinder.lst_of_cylinders:

            if cylinder.recognized:
                TestCylinder.num_of_recognized_cylinders += 1



class TestWall(TestObject):

    lst_of_wall_objects = []

    def __init__(self,name,height,distance = 1.5,min_angle = 0,max_angle = 0,length = 0):

        TestObject.__init__(self)

        self.name = name
        self.height = height
        self.distance = distance
        self.min_angle = min_angle
        self.max_angle = max_angle
        # self.segments = segments
        self.length = length

        self.isWall = True

        self.min_idx = 0
        self.max_idx = 0

        self.lst_of_wall_objects.append(self)

    # def find_segments(self):
    #
    #     seg_vals = []
    #
    #     lst_of_vals = sorted(config.SEGMENTS_MIN_TO_VAL.keys())
    #     for idx,val in enumerate(lst_of_vals):
    #         if self.startAngle > lst_of_vals[idx] and self.startAngle < lst_of_vals[idx+1]:
    #             seg_vals.append(lst_of_vals[idx])
    #
    #     for idx,val in enumerate(lst_of_vals):
    #         if self.endAngle > lst_of_vals[idx] and self.endAngle < lst_of_vals[idx+1]:
    #             if idx not in seg_vals
    #             seg_vals.append(lst_of_vals[idx])


class DistTestResult:
    ERROR_INF_AVG =  "Avg is INF"
    ERROR_NAN_AVG =  "Avg is NaN"
    ERROR_ZERO_AVG = "Avg is Zero"
    ERROR_DIST_DIFF_TOO_BIG = "Distance difference is too big"
    ERROR_OBJECT_TOO_FAR = "Object is too far from target"
    ERROR_STD_TOO_BIG = "STD too big"
    ERROR_UNSTABLE_ANGLE = "Unstable angle"
    ERROR_TOO_MANY_NANS = "Too many Nans in readings"
    ERROR_TOO_MANY_ZEROS = "Too many Zeros in readings"

    def __init__(self):

        self.obj_id = 0
        self.idx = 0
        self.ok = False
        self.err_msg = ""
        self.test_angle = 0
        self.original_distance = 0
        self.avg_range = 0
        self.avg_obj = None
        self.diff = 0
        self.num_of_nans = 0
        self.num_of_zeros = 0
        self.recognition_percent = 0
        self.recognition_ranges = []

    def calc_recognition_percent(self,desired_distance):
        # deep check to validate recognition by percentage
        ranges_lst = []
        counter = 0
        for val in self.avg_obj['ranges']:
            if abs(val - desired_distance) <= config.DISTANCE_ERROR_THRESHOLD:
                counter += 1
                ranges_lst.append(val)
        percent = int(float(counter) / config.NUM_OF_LIDAR_MSGS_TO_TEST * 100)

        self.recognition_ranges = ranges_lst

        return percent

    def calc_recognition_percent_Turn_Small_left(self,desired_distance):
        # deep check to validate recognition by percentage
        ranges_lst = []
        counter = 0
        for val in self.avg_obj['ranges']:
            if abs(val - desired_distance) <= config.CYL_TURN_SMALL_LEFT_DISTANCE_ERROR_THRESHOLD:
                counter += 1
                ranges_lst.append(val)
        percent = int(float(counter) / config.NUM_OF_LIDAR_MSGS_TO_TEST * 100)

        self.recognition_ranges = ranges_lst

        return percent


class HeadCameraPointClass:
    def __init__(self,x,y,z):
        self.x = x
        self.y = y
        self.z = z
        self.r = 0
        self.theta = 0 

    def get_r(self):
        self.r=math.sqrt(math.pow(self.y,2) + math.pow(self.x,2))
        return self.r

    def get_theta(self):
        self.theta=math.atan(self.y/self.x)
        return self.theta

class ObjPointClass:

    points = []
    robot_x = 0.0
    robot_y = 0.0

    def __init__(self,x,y,z,data_field,trans,rot,desired_r,desired_theta,robot_pos,num):

        self.original_x = x
        self.original_y = y
        self.original_z = z
        self.data_field = data_field
        self.desired_r = desired_r
        self.desired_theta = desired_theta
        self.robot_pos = robot_pos
        self.point_num = num

        self.is_relevant = False
        self.is_false_alarm = False
        self.is_obstacle = (self.data_field == 1)

        self.trans = trans
        self.rot = rot
        self.new_x = 0
        self.new_y = 0
        self.new_z = 0
        self.r = 0
        self.theta = 0

        self.get_baslinke_pos()
        self.get_r_theta_from_robot()
        self.get_r_diff()
        self.get_theta_diff()
        # self.print_point()


    def get_baslinke_pos(self):

        if not self.trans or not self.rot:
            self.new_x,self.new_y,self.new_z = self.original_x,self.original_y,self.original_z
            return

        self.new_x, self.new_y, self.new_z = helpers.convert_from_camFrame_to_baseLinkFrame(self.trans, self.rot,
                                                                                            self.original_x,
                                                                                            self.original_y,
                                                                                            self.original_z)
        self.new_y *= -1

    def get_r_diff(self):
        self.r_diff = abs(self.r - self.desired_r)

    def get_theta_diff(self):
        self.theta_diff = abs(self.theta - self.desired_theta)

    def get_r_theta_from_robot(self):

        self.r,self.theta = helpers.calc_r_teta_from_point_in_space(self.robot_pos["pos_x"],
                                                                    self.robot_pos["pos_y"],
                                                                    self.new_x,
                                                                    self.new_y)


    def print_point(self):
        if self.data_field == 1:
            print " [{}] x: {:<.3f}  y: {:<.3f}  z: {:<.3f}    R: {:.3f}  Theta: {:.3f}   Relevant:  {}  ".format(self.point_num,
                                                                                                                        self.new_x,
                                                                                                                        self.new_y,
                                                                                                                        self.new_z,
                                                                                                                        self.r,
                                                                                                                        self.theta,
                                                                                                                        self.is_relevant)


class ZMQObjPointClass:

    points = []
    robot_x = 0.0
    robot_y = 0.0

    # enum PointState {
    # CLEAR = 0,
    # OBSTACLE = 255,
    # BURN = 2,
    # ABYSS = 3,
    # GLARE = 4,
    # FILTER = 5,
    # // SMUDGING_EDGES = 4,
    # // UNKNOWN = 5,
    # };

    def __init__(self,x,y,z,data_field,desired_r,desired_theta,robot_pos,num):

        self.original_x = x
        self.original_y = y
        self.original_z = z
        self.data_field = data_field
        self.desired_r = desired_r
        self.desired_theta = desired_theta
        self.robot_pos = robot_pos
        self.point_num = num

        self.is_relevant = False
        self.is_false_alarm = False
        self.is_obstacle = (self.data_field == 255)

        self.new_x = 0
        self.new_y = 0
        self.new_z = 0
        self.r = 0
        self.theta = 0

        self.new_x,self.new_y,self.new_z = self.original_x,self.original_y,self.original_z

        self.get_r_theta_from_robot()
        self.get_r_diff()
        self.get_theta_diff()
        self.print_point()

    def get_r_diff(self):
        self.r_diff = abs(self.r - self.desired_r)

    def get_theta_diff(self):
        self.theta_diff = abs(self.theta - self.desired_theta)

    def get_r_theta_from_robot(self):

        self.r,self.theta = helpers.calc_r_teta_from_point_in_space(self.robot_pos["pos_x"],
                                                                    self.robot_pos["pos_y"],
                                                                    self.new_x,
                                                                    self.new_y)


    def print_point(self):
        if self.data_field != 5:
            print " [{}] x: {:<.3f}  y: {:<.3f}  z: {:<.3f}    R: {:.3f}  Theta: {:.3f}   Relevant:  {}  ".format(self.point_num,
                                                                                                                        self.new_x,
                                                                                                                        self.new_y,
                                                                                                                        self.new_z,
                                                                                                                        self.r,
                                                                                                                        self.theta,
                                                                                                                        self.data_field)