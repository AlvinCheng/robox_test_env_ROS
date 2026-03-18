#!/usr/bin/env python
# encoding: utf-8

# 


from time import sleep

from generic_lib.msg import tiltAdvanceStatus
from std_msgs.msg import Int16
from utils import config
from base.section_base import SectionBase
from utils import helpers
from utils.zmq_publisher import zmqPublisher
from utils.zmq_subscriber import zmqSubscriber
from utils.robox_helpers import  RoboxHelpers


class ATPTilt(SectionBase):
    DOWN_ANGLE = -30
    UP_ANGLE = 30
    ZERO_ANGLE = 0

    ANGLE_DIFF_THRESH = 2
    ADC_DIFF_THRESH = 100

    ERR_NOT_AT_SAME_POSITION = "Tilt movement is not stable"
    ERR_TILT_IS_NOT_CALIBRATED = "Tilt is not calibrated properly"
    ERR_UP_ANGLE = "Tilt angle is not good going up"
    ERR_DOWN_ANGLE = "Tilt angle is not good going down"

    ERR_ADC_DIFF_TOO_BIG = "Tilt ADC diff too big"
    ERR_ANGLE_DIFF_TOO_BIG = "Tilt Angle diff too big"

    def __init__(self):

        super(ATPTilt, self).__init__(config.ATP_TILT_TEST)
        self.calibration_pub = RoboxHelpers()

    def resetParams(self):
        self.calibrated = False
        self.up_ok = False
        self.down_ok = False
        self.finished_movememnt = False
        self.initial_angle = None
        self.final_angle = None
        self.initial_adc = None
        self.final_adc = None
        self.adc_diff = None
        self.angle_diff = None
        self.terminals = []
        self.status_msg = None
        self.errors_lst = []
        self.is_successful = False
        self.section_status = config.SECTION_TESTING

    def are_all_tests_ok(self):
        return self.is_successful

    def start_calibration(self):
        # over write
        self.start_test()

    def start_test(self):
        # over write
        self.resetParams()

        self.log_to_screen("Start TILT calibration & test:")
        self.advance_status_sub = zmqSubscriber("Tilt/advance_status", tiltAdvanceStatus, self.tilt__callback)
        #helpers.start_node_in_new_terminal("command_parser",[])
        #helpers.start_node_in_new_terminal("robot_manager",[])
        # self.calibration_pub = rospy.Publisher("Tilt/calibrate",Int16,queue_size=5)
        # self.motor_off_pub = rospy.Publisher("Tilt/motor_off",Int16,queue_size=5)

        self.log_to_screen("1. Calibration")

        tries_counter=0
        while tries_counter<5:
            # self.calibration_pub.publish(Int16(0))
            self.calibration_pub.pub_sys_command("TILT_CALIBRATE","Imu")
            tries_counter+=1
            sleep(1)
        # self.motor_off_pub.publish(Int16(1))
        sleep(4)
        #self.roboxHelper.stop_command_parser_nodes()
        '''
        #get the last 4 lines
        latestLogFile=helpers.getLatestLogFile()
        with open("{}{}".format(config.LOGS_TILT_NODE_DIR,latestLogFile)) as f:
            last_lines = f.readlines()[-4:]
            for line in last_lines:
                self.log_to_screen("{}".format(line))
                print line
                if "MANUAL" in line:
                    self.log_to_screen("Did not received HEAD tablet IMU Data,Please confirm whether the sensor is available and the temi launcher is running") 
                    self.calibrated = False
                    #self.motor_off_pub.publish(Int16(0))
                    self.log_to_screen(" ---- Failed")
                    self.end_test()
                    return
        '''

        ans = self.pop_dialog_and_wait(config.STR_TILT_FINISHED)

        if ans:
            # self.calibration_pub.publish(Int16())
            #self.roboxHelper.kill_robot_nodes(config.ROBOT_MANAGER_NODE)
            #self.roboxHelper.kill_robot_nodes(config.COMMAND_PARSER_NODE)
            #sleep(1)
            self.log_to_screen(" ---- Success")
            self.calibrated = True
            # self.motor_off_pub.publish(Int16(0))
        else:
            self.calibrated = False
            # self.motor_off_pub.publish(Int16(0))
            self.log_to_screen(" ---- Failed")
            self.end_test()
            return

            # calibrat tilt automatically
            # self.calibration_pub.publish(Int16(0))

        # user check
        self.log_to_screen("2. UP test")
        self.test_up_angle()
        self.log_to_screen("3. DOWN test")
        self.test_down_angle()

        if not self.roboxHelper.set_tilt_ang(0):
            return
        self.finished_movememnt = True
        sleep(1)
        self.log_to_screen("4. Parameters test")
        self.analyze_results()

        self.print_parameters()
        self.log_parameters_to_screen()

        self.end_test()

    def test_up_angle(self):

        if not self.roboxHelper.set_tilt_ang(self.UP_ANGLE):
            return

        question = config.STR_TILT_ANGLE_QUESTION.format(self.UP_ANGLE, self.UP_ANGLE)

        ans = self.pop_dialog_and_wait(question)
        if ans:
            self.log_to_screen(" ---- Success")
            self.up_ok = True
        else:
            self.up_ok = False
            self.log_to_screen(" ---- Failed")

    def test_down_angle(self):

        if not self.roboxHelper.set_tilt_ang(self.DOWN_ANGLE):
            return
        question = config.STR_TILT_ANGLE_QUESTION.format(self.DOWN_ANGLE, self.DOWN_ANGLE)

        ans = self.pop_dialog_and_wait(question)
        if ans:
            self.log_to_screen(" ---- Success")
            self.down_ok = True
        else:
            self.down_ok = False
            self.log_to_screen(" ---- Failed")

    def tilt__callback(self, msg):

        if self.calibrated:
            if not self.initial_adc:
                self.initial_adc = msg.TiltAdc
                self.initial_angle = msg.TiltAngle

        if self.finished_movememnt:
            if not self.final_adc:
                self.final_adc = msg.TiltAdc
                self.final_angle = msg.TiltAngle

    def print_parameters(self):

        helpers.print_dashed_line()

        print "Tilt Test Parameters:"
        print "\nInitial Angle : {}".format(self.initial_angle)
        print "Final Angle   : {}".format(self.final_angle)
        print "Angle Diff    : {}  ( {} )\n\n".format(self.angle_diff, self.ANGLE_DIFF_THRESH)

        print "Initial ADC   : {}".format(self.initial_adc)
        print "Final ADC     : {}".format(self.final_adc)
        print "ADC Diff      : {}  ( {} )".format(self.adc_diff, self.ADC_DIFF_THRESH)

    def log_parameters_to_screen(self):

        s = "===================\n"

        s += "Tilt Test Parameters:\n"
        s += "\nInitial Angle : {}\n".format(self.initial_angle)
        s += "Final Angle   : {}\n".format(self.final_angle)
        s += "Angle Diff    : {}  ( {} )\n\n".format(self.angle_diff, self.ANGLE_DIFF_THRESH)

        s += "Initial ADC   : {}\n".format(self.initial_adc)
        s += "Final ADC     : {}\n".format(self.final_adc)
        s += "ADC Diff      : {}  ( {} )\n".format(self.adc_diff, self.ADC_DIFF_THRESH)
        self.log_to_screen(s)

    def analyze_results(self):

        if not self.calibrated:
            self.errors_lst.append(self.ERR_TILT_IS_NOT_CALIBRATED)

        self.angle_diff = abs(self.initial_angle - self.final_angle)
        self.adc_diff = abs(self.initial_adc - self.final_adc)

        if self.adc_diff > self.ADC_DIFF_THRESH:
            self.errors_lst.append(self.ERR_ADC_DIFF_TOO_BIG)
        if self.angle_diff > self.ANGLE_DIFF_THRESH:
            self.errors_lst.append(self.ERR_ANGLE_DIFF_TOO_BIG)

        if not self.up_ok:
            self.errors_lst.append(self.ERR_UP_ANGLE)
        if not self.down_ok:
            self.errors_lst.append(self.ERR_DOWN_ANGLE)
        # self.log_to_screen(self.errors_lst)
        if not self.errors_lst:
            self.is_successful = True
