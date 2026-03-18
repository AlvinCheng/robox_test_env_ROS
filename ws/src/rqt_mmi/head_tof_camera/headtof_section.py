#!/usr/bin/env python

from utils import config
from utils import helpers
from time import sleep
import subprocess
import numpy as np
import math
from base.test_objects import TestClass
from base.section_base import SectionBase
from utils.zmq_subscriber import zmqSubscriber
from utils.zmq_publisher import zmqPublisher
from headtof_tests import *
from sensor_msgs.msg import PointCloud2
from generic_lib.msg import nodeCommand


class HeadCamTOFSection(SectionBase):
    NUM_OF_MSGS_TO_COLLECT = 3
    MAX_ODOM_ITERATIONS = 150
    MAX_TURN_ITERATIONS = 8

    ERROR_NO_ODOM_MSGS = "NO ODOM MESSAGES RECEIVED!"
    ERROR_NO_LIDAR_MSGS = "NO_LIDAR_MESSAGES RECEIVED!"
    ERROR_NO_HEADCAM_MSGS = "NO HEADCAM MESSAGES RECEIVED!"

    ERROR_TURNING_AROUND = "Error turning around to desired yaw"
    ERROR_BAD_INITIAL_LOCATION = "Initial Location Is Not Zero!"
    ERR_CYL_NOT_FOUND = "Could Not Find Desired Cyl"

    def __init__(self):
        # self.launch_file = config.HEADTOF_LAUNCH_FILE
        
        super(HeadCamTOFSection, self).__init__(config.HEADCAM_SENSOR_NAME)


        self.scam_msg_lst = []
        # self.scam_msg_dic_by_idx = {}
        self.last_scam_msg = None

        self.headCam_msg_lst = []
        self.last_headCam_msg = None

        self.avg_headCam_image_results = None

        #self.movement_publisher = None
        # self.tilt_publisher = None

        self.odom_msg_lst = []
        self.last_odom_msg = None
        self.first_odom_msg = None
        self.noise_check_result=False
        self.head_msg_counter = 0
        self.num_of_turn_iterations = 0

        self.test_cylMaxMinHeight = Test_CylMaxMinHeight(self, self.big_head_cyl)
        self.msg_selector = 0 # only select one msg in every 3 msgs

    def run(self):
        # overwrite the run method as the calibration and test are not separated yet!
        #sleep(15)
        self.start_test()
    
    def check_head_tof_nosie(self):
        if not self.roboxHelper.set_tilt_ang(0):
            return
        sleep(1)
        self.roboxHelper.pub_sys_command(config.TEAD_TOF_NOISE_CHECK)
        self.syscommand_sub = zmqSubscriber("syscommand", nodeCommand, self.syscommand_callback)

    def syscommand_callback(self,msg):
        if msg.command =="HEAD_TOF_NOISE_RESULT":
            self.syscommand_sub.unregister()
            if msg.subCommand == "BAD_TOF":
                self.noise_check_result=False
            elif msg.subCommand == "GOOD_TOF":
                self.noise_check_result=True
        
        if msg.command == config.HEAD_TF_CALIBRATE_SUCCUSS:
            print "result info:{}".format(msg.subCommand)

    def start_test(self):
        self.logger.print_log_start()
        self.section_status = config.SECTION_TESTING
        self.log_to_screen("START Head Camera TEST")


        #self.movement_publisher = rospy.Publisher(
        #   config.SET_RELATIVE_POSITION_TOPIC, Twist, queue_size=10)
        #self.tilt_publisher = rospy.Publisher(
        #    config.TILT_SET_ANGLE_TOPIC, Int16, queue_size=10)
        if not self.roboxHelper.set_tilt_ang(0):
                return
        
        if self.roboxHelper.getHeadTOFCameraType() == config.HEAD_ORBBEC_TOF_CAMERA_TYPE:
            self.roboxHelper.pub_sys_command(config.HEAD_TF_CAL)
            self.syscommand_sub = zmqSubscriber("syscommand", nodeCommand, self.syscommand_callback)
            return

        #check the noises
        self.check_head_tof_nosie()
        time_counter=0
        while time_counter<5:
            if self.noise_check_result:
                self.log_to_screen("Noise check test Passed")
                break
            sleep(1)
            time_counter+=1

        if not self.noise_check_result:
            self.log_to_screen("Noise check test Failed")
            return

        if not self.roboxHelper.set_tilt_ang(self.test_cylMaxMinHeight.TILT_DESIRED_ANGLE):
            return

        self.scam_sub = zmqSubscriber(
            config.SCAM_TOPIC, LaserScan, self.scam__callback)
            
        self.hcam_sub = zmqSubscriber(config.HEAD_CAMERA_POINT_CLOUD_TOPIC, PointCloud2, self.headCam__callback)
        
        self.log_to_screen("Start testing...")
        try:
            self.run_all_tests()
        except Exception as identifier:
            self.log_to_screen(
                "Test failed with exception... \n {}".format(identifier.message))
            self.end_test()
            return

        self.write_summary_log_to_file()

        self.print_sensor_results()

        # self.serialize_object_to_file()

        # kill all terminals

        # helpers.print_dashed_line()

        # sleep(2)

        self.finish_sensor_test()

        # self.summary_result_to_ui()

        # self.offer_recalibration()
        if self.check_if_need_to_re_calibrated():
            self.section_status = config.SECTION_CALIBRATING
            self.log_to_screen("Start HEAD TOF Camera Calibration")
            # start calibration
            # self.offer_recalibration_with_sdk()
            if self.check_if_need_to_recalibrate_distance():
                self.log_to_screen("Test Failed, but you need to recalibrate the distance firstly!!!!!")
                return
            
            self.offer_recalibration_for_tf()
            # self.offer_recalibration_for_false_alarm()
            self.section_status = config.SECTION_CALIBRATE_END
            self.log_to_screen("End HEAD TOF Camera Calibration")

            # How about re-run the ground camera test? maybe not needed?
            try:
                self.run_all_tests()
            except Exception as identifier:
                self.log_to_screen("Test failed with exception... \n {}".format(identifier.message))
                self.end_test()
                return
            self.write_summary_log_to_file()

            self.print_sensor_results()
            sleep(2)

            self.finish_sensor_test()
        else:
            pass

        self.end_test()


    def headCam__callback(self,msg):

        self.last_headCam_msg = msg

        if len(self.headCam_msg_lst) == self.NUM_OF_MSGS_TO_COLLECT:
            if self.msg_selector > 3:
                self.headCam_msg_lst.pop(0)
                self.headCam_msg_lst.append(msg)
                self.msg_selector = 0
            else:
                self.msg_selector += 1
            return

        self.headCam_msg_lst.append(msg)

    def scam__callback(self, msg):

        self.last_scam_msg = msg

        self.scam_msg_lst.append(msg)

    def odometry__callback(self, msg):

        if not self.first_odom_msg:
            self.first_odom_msg = msg

        else:
            self.last_odom_msg = msg

        self.odom_msg_lst.append(msg)

    def write_summary_log_to_file(self):

        orig_stdout = sys.stdout
        summary_file = open(self.summary_file, "w+")
        sys.stdout = summary_file

        for test in TestClass.lst_of_all_tests:
            test.print_test_results()
            test.print_test_summary()
            summary_file.write("\n\n")
        sys.stdout = orig_stdout

    def get_robot_last_position(self):

        if not self.last_odom_msg:
            sleep(2)
            if not self.last_odom_msg:
                raise Exception(self.ERROR_NO_ODOM_MSGS)

        last_msg = self.last_odom_msg  # change to -1

        new_odom_obj = {}

        stamp = helpers.stamp2str(last_msg.header.stamp)
        pos_x = last_msg.pose.pose.position.x
        pos_y = last_msg.pose.pose.position.y
        (roll, pitch, yaw) = helpers.convert_quaternion_to_euler(last_msg.pose.pose)

        yaw = helpers.yaw_normalization(yaw)  # fix odomery flipped yaw

        new_odom_obj['stamp'] = stamp
        new_odom_obj['pos_x'] = round(pos_x, config.DIGITS_TO_ROUND)
        new_odom_obj['pos_y'] = round(pos_y, config.DIGITS_TO_ROUND)
        new_odom_obj['yaw'] = round(yaw, config.DIGITS_TO_ROUND)
        #        new_odom_obj['msg_idx'] = msg_idx

        return new_odom_obj

    def check_if_need_to_re_calibrated(self):

        ans = False

        if not self.test_cylMaxMinHeight.is_successful:
            if self.test_cylMaxMinHeight.ERR_VALUES_ARE_NAN not in self.test_cylMaxMinHeight.errors_lst:
                ans = True

        return ans

    def check_if_need_to_recalibrate_distance(self):
        test = self.test_cylMaxMinHeight

        if test.is_successful:
            return

        relevant_errors = [test.ERR_BAD_DISTACE,
                           test.ERR_FALSE_ALARM] #false alarm not implemented in head

        has_err = any(err in relevant_errors for err in test.errors_lst)
        if not has_err:
            return False
        else:
            return True

    def offer_recalibration_with_sdk(self):

        test = self.test_cylMaxMinHeight

        if test.is_successful:
            return

        relevant_errors = [test.ERR_BAD_DISTACE,
                           test.ERR_FALSE_ALARM] #false alarm not implemented in head

        has_err = any(err in relevant_errors for err in test.errors_lst)
        if not has_err:
            return

        # print "\n\nChecking if {} needs to be Re-Calibrated...\n".format(self.sensor_name)
        # sleep(1)

        usr_msg = "Bad Depth Data!\n\n" \
                  "This {} sensor needs to be Re-Calibrated with the camera's SDK.\n".format(self.sensor_name)
        usr_msg += "Re-Calibrating the sensor now.\n"

        usr_ans = helpers.ask_user_a_question(usr_msg)

        if usr_ans:
            # self.turn_back_robot_to_base()
            os.system("python {} {}".format(self.calibration_file_path, self.robot_name))

    def offer_recalibration_for_tf(self):

        test = self.test_cylMaxMinHeight

        if test.is_successful:
            return

        relevant_errors = [test.ERR_BAD_CYL_HEIGHT_HIGH,
                           test.ERR_BAD_CYL_HEIGHT_LOW,
                           test.ERR_BAD_ANGLE]


        # if test.ERR_BAD_HEIGHT in test.errors_lst:
        #     return # There is a height calculation error, tf wont help

        has_err = any(err in relevant_errors for err in test.errors_lst)
        if not has_err:
            return

        # print "\n\nChecking if {} needs to be Re-Calibrated...\n".format(self.sensor_name)
        # sleep(1)

        usr_msg = "This robot's {} sensor TF settings need to be Re-Calibrated.\n".format(
            self.sensor_name)
        usr_msg += "Re-Calibrating TF now.\n"

        # usr_ans = helpers.ask_user_a_question(usr_msg)
        self.log_to_screen(usr_msg)

        # desired_yaw = self.test_cylMaxMinHeight.obj_to_look_at.angle
        # desired_dist = self.test_cylMaxMinHeight.obj_to_look_at.distance
        result = self.test_cylMaxMinHeight.recalibrate_headCam_tilt_tf()
        self.test_cylMaxMinHeight.print_calibration_results()
        self.test_cylMaxMinHeight.send_calibration_results_to_screen()
        if result:
            if self.test_cylMaxMinHeight.calibration_success:
                # self.test_cylMaxMinHeight.write_new_tf_params_to_files()
                self.test_cylMaxMinHeight.update_calibration_params()
            self.finish_sensor_calibration()
        else:
            print "\n\n *** Calibration Failed *** \n\n"
            self.log_to_screen("\n\n *** Calibration Failed *** \n\n")

