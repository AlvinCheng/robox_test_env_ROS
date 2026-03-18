#!/usr/bin/env python
from utils import config
from utils import helpers
from time import sleep
import numpy as np
import subprocess
from base.section_base import SectionBase
# what do we check here?

class ATPGCAM(SectionBase):

    def __init__(self):
        
        super(ATPGCAM, self).__init__(config.ATP_GCAM_BASIC_TEST)


    def are_all_tests_ok(self):
        return self.test_result

    def resetParams(self):
        self.section_status = config.SECTION_TESTING
        self.is_to_test=False
        self.test_result=False
        
        

    def start_calibration(self):
        # over write
        self.start_test()

    def start_test(self):
        # over write
        # what do we check here
        self.resetParams()
        self.roboxHelper.stop_ground_tof_nodes()
        self.globalState.load_test_results()
        if True: #self.isGroundCamCaliSuccess():
            desiredCalibrationDis=590#self.calDesiredCalibrationDis(self.getBase_groundCam_roll())
            desiredCalibrationDisStr=str(int(desiredCalibrationDis))

            #1.calibration firstly
            self.log_to_screen("The Ground camera is calibrating automatically Firstly......")
            process = subprocess.Popen([config.SDK_GROUND_CAM_EXAMPLE_FILE_PATH, desiredCalibrationDisStr
                            ,config.AUTO_TEST_MODE_GCAM_DIS_CALIBRATION], stdout=subprocess.PIPE) 
            logs = ""
            while True:
                output = process.stdout.readline()
                if output == '' and process.poll() is not None:
                    break
                if output:
                    print output.strip()
                    logs = output.strip()
                    #self.output += logs
                    self.log_to_screen(logs)
                    if config.GROUND_CAL_FINISHED_KEY_WORD in output:
                        self.is_to_test=True

            #2.to Test distance then
            if self.is_to_test:
                self.log_to_screen("waiting for the distance test....")
                sleep(10)
                logs = ""
                process = subprocess.Popen([config.SDK_GROUND_CAM_EXAMPLE_FILE_PATH, desiredCalibrationDisStr
                            ,config.AUTO_TEST_MODE_GCAM_DIS_TEST], stdout=subprocess.PIPE)
                while True:
                    output = process.stdout.readline()
                    if output == '' and process.poll() is not None:
                        break
                    if output:
                        print output.strip()
                        logs = output.strip()
                        self.log_to_screen(logs)
                        if config.GROUND_CAL_SUCCUSS_KEY_WORD in output:
                            self.test_result=True

        else:
            self.log_to_screen("Calibrate Yaw and Roll fisrt")
        self.end_test()
   
        
    def calDesiredCalibrationDis(self,rollValue):
        disCamFromGround=self.getDisCamfromGround()
        desiredCalibrationDis=disCamFromGround*1000/math.cos(rollValue)
        print "desiredCalibrationDis:{}".format(desiredCalibrationDis)
        return desiredCalibrationDis
       

    def getBase_groundCam_roll(self):
        caliDataDict=self.globalState.get_calibration_data(config.GROUNDCAM_SENSOR_NAME, True)
        print caliDataDict
        return caliDataDict["base_groundCam_roll"]
    
    def isGroundCamCaliSuccess(self):
        if self.globalState.get_test_result(config.GROUNDCAM_SENSOR_NAME, True) == config.TEST_RESULT_SUCCESS:
            return True
        else:
            return False

    def getDisCamfromGround(self):
        caliDataDict=self.globalState.get_calibration_data(config.GROUNDCAM_SENSOR_NAME, False)
        print caliDataDict
        return caliDataDict["base_groundCam_z"]

    def end_test(self):
        super(ATPGCAM,self).end_test()
        self.roboxHelper.launch_ground_tof_nodes()

