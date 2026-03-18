#!/usr/bin/env python
from utils import config
from utils import helpers
from time import sleep
import subprocess
import numpy as np
import string
from base.section_base import SectionBase
# what do we check here?

class ATP_ORBBEC_GRGB(SectionBase):
    MAX_TEST_TIMES =3
    ERR_LOW_RGB_FPS = 10
    MIN_DEPTH_FRAMES = 10
    RGB_FPC_COLLECT_NUM = 20
    def __init__(self):
        super(ATP_ORBBEC_GRGB, self).__init__(config.ATP_GCAM_BASIC_TEST)

    def are_all_tests_ok(self):
        return ((self.is_grgb_fps_good and self.is_grgb_func_good))
    
    def resetParams(self):
        self.is_grgb_func_good = False
        self.is_grgb_fps_good= False
        self.section_status = config.SECTION_TESTING

    def start_calibration(self):
        # over write
        self.start_test()

    def start_test(self):
        self.roboxHelper.stop_ground_tof_nodes()
        self.resetParams()
        #busID=self.roboxHelper.getGroundCameraBusID()
        command="{} {} {} {}".format(config.SDK_ORBBEC_NES_CAM_FILE_PATH,'g',1,1)
        #self.log_to_screen("current ground camera bus id:{}".format(busID))
        process = subprocess.Popen(command, shell=True, stdout=subprocess.PIPE)
        logs = ""
        depth_frame_counter  = 0
        avg_rgb_fps = 0
        fps_counter = 0
        sum_fps = 0
        #read result within 20s
        while True:
            output = process.stdout.readline()
            #if output == '' and process.poll() is not None:
            if fps_counter == ATP_ORBBEC_GRGB.RGB_FPC_COLLECT_NUM:
                break
            elif config.NEW_DEPTH_GET_STREAM in output:
                depth_frame_counter += 1
            elif config.NEW_RGB_AVG_FPS in output:
                print output.strip()
                self.log_to_screen(output.strip())
                tmp_fps = string.atof(output.strip().split("Camera rgb FPS:")[1])
                sum_fps += tmp_fps
                fps_counter += 1
        avg_rgb_fps = sum_fps / fps_counter
        print "avg_rgb_fps:{} depth_frame_counter:{}".format(avg_rgb_fps,depth_frame_counter)
        if avg_rgb_fps > ATP_ORBBEC_GRGB.ERR_LOW_RGB_FPS:
            self.is_grgb_fps_good = True
        else:
            self.log_to_screen("the fps rate is too low")

        if depth_frame_counter > ATP_ORBBEC_GRGB.MIN_DEPTH_FRAMES:
            self.is_grgb_func_good = True
        else:
            self.log_to_screen("can't get depth frame")
        if self.is_grgb_fps_good and self.is_grgb_func_good:
            self.log_to_screen("rgb test success!!")

        #self.log_to_screen("The Head RGB is now running......")
        self.roboxHelper.stop_camer_driver_test_nodes()
        sleep(1)
        self.roboxHelper.launch_ground_tof_nodes()
        self.end_test()

