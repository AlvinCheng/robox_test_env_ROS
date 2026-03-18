# Basic Test class


from time import sleep

import std_msgs
from generic_lib.msg import mbAdvanceStatus
from generic_lib.msg import tiltTo, tiltAdvanceStatus
from python_qt_binding.QtCore import Signal, QThread
from std_msgs.msg import Int16
from std_msgs.msg import UInt32

from global_state import GlobalState
from sensor_class import SensorBase
from utils import config, helpers
from utils.robox_helpers import RoboxHelpers
from utils.zmq_publisher import zmqPublisher
from utils.zmq_subscriber import zmqSubscriber


class SectionBase(QThread, SensorBase):
    update_state_signal = Signal(str, int, str)  # sectionID, statusID, details
    draw_ui_signal = Signal(str, str, str)  # sectionID, arg1, arg2
    show_instructions_signal= Signal(str,str)
    update_button_color_signal= Signal(str)
    update_button_state_signal= Signal(bool)
   

    def __init__(self, sensor_name="Default-Sensor"):
        robot_name = helpers.get_robot_name()
        QThread.__init__(self)
        SensorBase.__init__(self, sensor_name, robot_name)
        # self.test_name = sensor_name
        self.globalState = GlobalState()
        self.roboxHelper = RoboxHelpers()
        self.section_status = config.SECTION_TESTING
        self.log = None
        self.reply_from_ui = None
        self.resetParams()
        self.lidar_type = self.roboxHelper.getLidarType()

    def resetParams(self):
        pass

    def get_name(self):
        return self.sensor_name

    def check_environment(self):
        pass

    def update_state(self):
        self.update_state_signal.emit(self.sensor_name, self.section_status, self.log)

    def show_user_instruction(self,instructions):
        self.show_instructions_signal.emit(self.sensor_name,instructions)

    def log_to_screen(self, s):
        self.log = s
        self.update_state()

    def pop_dialog_and_wait(self, s):
        self.section_status = config.SECTION_WAIT_USER_INPUT
        self.reply_from_ui = None
        self.log_to_screen(s)
        # wait for reply from UI thread
        while self.reply_from_ui == None:
            continue

        self.section_status = config.SECTION_TESTING
        return self.reply_from_ui
        #     pass

    def pop_dialog2_and_wait(self, s):
        self.section_status = config.SECTION_WAIT_USER_INPUT2
        self.reply_from_ui = None
        self.log_to_screen(s)
        # wait for reply from UI thread
        while self.reply_from_ui == None:
            continue

        self.section_status = config.SECTION_TESTING
        return self.reply_from_ui

    def get_section_result(self):
        return self.are_all_tests_ok()

    def start_test(self):
        # virtual
        self.section_status = config.SECTION_TESTING
        self.update_state()
        self.resetParams()

    def end_test(self):
        self.section_status = config.SECTION_END
        self.summary_result_to_ui()

        if self.are_all_tests_ok():
            self.globalState.new_test_results_dict[self.sensor_name] = config.TEST_RESULT_SUCCESS
        else:
            self.globalState.new_test_results_dict[self.sensor_name] = config.TEST_RESULT_FAILED

        #check the all test items result
        allpass=True
        result_dict=self.globalState.get_test_result_dict(True)
        if len(result_dict)!=self.globalState.test_items_len:
            allpass=False
            self.update_button_state_signal.emit(allpass)
            return

        for k,v in result_dict.items():
            if v==config.TEST_RESULT_FAILED:
                allpass=False
                break
        self.update_button_state_signal.emit(allpass)

            
    def start_calibration(self):
        # virtual
        self.section_status = config.SECTION_CALIBRATING
       
    
    def end_calibration(self):
        # virtual for now
        pass

    def run(self):
        if self.globalState.get_test_result(self.sensor_name, False) == config.TEST_RESULT_UNKNOWN \
        or self.globalState.get_test_result(self.sensor_name, False) == config.TEST_RESULT_FAILED:
            self.start_calibration()
        else:
            self.start_test()

        print 'thread finished'
