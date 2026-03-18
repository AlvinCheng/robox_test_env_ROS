#!/usr/bin/env python
from utils import config
from utils import helpers
from time import sleep
import threading
import subprocess
import numpy as np
from base.section_base import SectionBase
# what do we check here?

class ATPHCAM(SectionBase):
    TYIES_TIMES =2

    def __init__(self):
        super(ATPHCAM, self).__init__(config.ATP_HCAM_BASIC_TEST)
        self.resetParams()

    def are_all_tests_ok(self):
        return self.test_result

    def start_calibration(self):
        # over write
        self.start_test()

    def resetParams(self):
        self.test_result =False
        self.test_result_output=""
        self.section_status = config.SECTION_TESTING
        self.process =None
        self.head_tof_type = self.roboxHelper.getHeadTOFCameraType()
        


    def analyseResult(self):
        logs = ""
        while True:
            output = self.process.stdout.readline()
            if output == '' and self.process.poll() is not None:
                break
            if output:
                logs = output.strip()
                self.test_result_output += logs
                self.log_to_screen(logs)
        if config.HEAD_TOF_DIS_CALIBRATION_GOOD in self.test_result_output and config.HEAD_TOF_NOISE_GOOD in self.test_result_output:
            self.test_result =True

    def calibrate_distance(self):
        if not self.roboxHelper.set_tilt_ang(0):
            return
        self.process = subprocess.Popen([config.SDK_HEAD_CAM_EXAMPLE_FILE_PATH,config.HCAM_DIS_CALIBRATION_PARAM,
                        config.AUTO_TEST_MODE_HCAM_DIS_CALIBRATION,"0"], stdout=subprocess.PIPE)



    def start_test(self):
        # over write
        # what do we check here
        if self.head_tof_type == config.HEAD_INMOTION_TOF_CAMERA_TYPE:
            self.roboxHelper.stop_head_tof_nodes() 
            self.log_to_screen("The Head camera is calibrating automatically......")
            test_times=0
            while test_times < ATPHCAM.TYIES_TIMES:
                self.resetParams()
                self.calibrate_distance()
                self.analyseResult()
                test_times +=1
                if self.test_result:
                    break
        else:
            self.log_to_screen("Orbbec camera needn't calibrate distance!!")
            self.test_result =True
        self.roboxHelper.launch_head_tof_nodes()
        self.end_test()


