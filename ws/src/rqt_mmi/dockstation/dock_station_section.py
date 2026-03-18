#!/usr/bin/env python

from time import sleep
from utils import config
from utils import helpers
from base.section_base import SectionBase
from sensor_msgs.msg import LaserScan
import time
import math
import warnings
import numpy as np
import dock_station_test

class ATPDOCKSTATION(SectionBase):
    def __init__(self):
        super(ATPDOCKSTATION, self).__init__(config.ATP_DOCK_STATION_RECOGNITION)
        self.resetParams()

    def start_calibration(self):
        self.start_test()

    def start_test(self):
        self.section_status = config.SECTION_TESTING
        self.resetParams()
        self.create_tests()

        self.run_all_tests()
        #self.print_results()
        #self.end_test()



    def resetParams(self):
        self.lst_of_sensor_tests=[]

    def create_tests(self):

        self.dockstation_690_rpm_test = dock_station_test.Test_DockStationRecognition(self,config.LIDAR_SPEED_RPM_690_PERCENT,config.LIDAR_RPM_690,config.DOCK_STATION_RECOGNITION_690RPM)
        # self.dockstation_690_rpm_test = dock_station_test.Test_DockStationRecognition(self,config.LIDAR_FREQUENCY_RPM,config.DOCK_STATION_RECOGNITION_690RPM)
        #self.dockstation_400_rpm_test = dock_station_test.Test_DockStationRecognition(self,config.LIDAR_FREQUENCY_RPM_LOW,config.DOCK_STATION_RECOGNITION_400RPM)

    def run_all_tests(self):
        self.dockstation_690_rpm_test.start_test()

 

