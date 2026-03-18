#!/usr/bin/env python
from utils import config
from utils import helpers
from time import sleep
import subprocess
import numpy as np
import string
from base.section_base import SectionBase
# what do we check here?

class ATPHRGBMETHODSUNNY(SectionBase):
    MAX_TEST_TIMES =3
    def __init__(self):
        super(ATPHRGBMETHODSUNNY, self).__init__(config.ATP_HRGB_BASIC_TEST_METHOD_SUNNY)

    def are_all_tests_ok(self):
        return (self.is_rgb_good and self.is_hrgb_fps_good and self.is_hrgb_usb_signal_good and self.support_resolution)
    
    def resetParams(self):
        self.is_rgb_good = False
        self.is_hrgb_fps_good=True
        self.is_hrgb_usb_signal_good=True
        self.support_resolution =True
        self.section_status = config.SECTION_TESTING

    def start_calibration(self):
        # over write
        self.start_test()

    def start_test(self):
        try_times=0
        self.roboxHelper.stop_head_tof_nodes()
        while not self.are_all_tests_ok() and try_times<ATPHRGBMETHODSUNNY.MAX_TEST_TIMES:
            self.resetParams()
            failed_counter = 0
            self.log_to_screen("The Head RGB is now running......")

            command="ls -l /dev/headcam_rgb"
            deviceinfo_str=helpers.get_answer_from_cmd(command)
            video_str=deviceinfo_str.split(" ")[-1].strip('\n')
            print "video_str:{}".format(video_str)

            command="cat /sys/class/video4linux/{}/device/../manufacturer".format(video_str)
            manufacturer = helpers.get_answer_from_cmd(command)
            if "MTD" in manufacturer:
                command="timeout 30 guvcview -w 3 -d /dev/headcam_rgb -f YUYV -x 720x480"
            else:
                command="timeout 30 guvcview -w 3 -d /dev/headcam_rgb -f YUYV -x 800x600"
            process = subprocess.Popen(command, shell=True, stdout=subprocess.PIPE)
            #sleep(25)
            lst_fps_values=[]

            sleep(3)

            logs = ""
            while True:
                output = process.stdout.readline()
                if output == '' and process.poll() is not None:
                    break
                if output:
                    #print output.strip()
                    logs = output.strip()
                    if "Unable to dequeue" in logs:
                        failed_counter += 1
                    if "(fps)" in logs:
                        lst_str=logs.split()
                        ref_value=string.atof(lst_str[2].split(":")[1])
                        ts_value=string.atof(lst_str[3].split(":")[1])
                        frames_value=string.atof(lst_str[4].split(":")[1])
                        print "ref_value:{}".format(ref_value)
                        print "ts_value:{}".format(ts_value)
                        fps=1000000000*frames_value/(ts_value-ref_value)
                        print "fps={}".format(fps)
                        lst_fps_values.append(fps)

                    self.log_to_screen(logs)

            #output the suport fps and video format
            command="uvcdynctrl -d /dev/{} -f".format(video_str)
            rgbCamraInfo=helpers.get_answer_from_cmd(command)
            #self.log_to_screen(rgbCamraInfo)
            
            self.log_to_screen("usb signal failures {}".format(failed_counter))
            #lst_fps_values.pop(0)
            print "lst_fps_values 11111111:{}".format(lst_fps_values)
            lst_fps_values=lst_fps_values[-7:]
            print "lst_fps_values 22222222:{}".format(lst_fps_values)
            average_fps=np.nanmean(lst_fps_values)
            self.log_to_screen("hrgb fps: {}".format(average_fps))

            #analyse test result
            if failed_counter > 6:
                self.is_hrgb_usb_signal_good = False
                self.log_to_screen("usb signal failed too many times")
                self.end_test()
                return

            #for MDT
            rgbCamraInfo= rgbCamraInfo.split("Pixel format: YUYV")[1]
            self.log_to_screen("manufacturer:{} surport resolution for YUV {}".format(manufacturer,rgbCamraInfo))
            hrgb_value_threshhold =config.HRGB_FPS_VALUE_THRESHOLD_20
            support_resolution_lst =config.MTD_HRGB_SUPPORT_YUV_RESOLUTION_LST
            if not "MTD" in manufacturer:
                hrgb_value_threshhold=config.HRGB_FPS_VALUE_THRESHOLD_15
                support_resolution_lst =config.SUNNY_HRGB_SUPPORT_YUV_RESOLUTION_LST

            #begin analyse
            for resolution_value in support_resolution_lst:
                if resolution_value not in rgbCamraInfo:
                    self.support_resolution =False
                    self.log_to_screen("do not support resolution {}".format(resolution_value))
                    self.end_test()
                    return
            
            if average_fps<hrgb_value_threshhold:
                self.is_hrgb_fps_good = False
                self.log_to_screen("the fps rate is too low")
                self.end_test()
            
            ans = self.pop_dialog_and_wait(config.STR_RGB_CHECK)
            if ans:
                self.is_rgb_good = True
            else:
                self.is_rgb_good = False

            try_times+=1

        # self.save_robot_param_dic()
        self.roboxHelper.launch_head_tof_nodes()
        self.end_test()

