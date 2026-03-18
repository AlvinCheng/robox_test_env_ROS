#!/usr/bin/env python
from utils import config
from python_qt_binding.QtCore import Signal, QThread
from utils import helpers
from base.global_state import GlobalState
from foxconn_mes import foxconnservice
import datetime
from datetime import datetime
import time
from utils import config
import json
from mb_smt_test import mb_test
import os

class FoxconnServiceQThread(QThread):
	foxconn_service_finished_signal = Signal(int, str)
	thread_type = "upload"
	sn_number = ""
	def __init__(self, thread_type='upload', sn_number='',test_mode=''):
		QThread.__init__(self)
		self.thread_type = thread_type
		self.sn_number = sn_number
		self.test_mode = test_mode
        	self.mGlobal = GlobalState()

	def start_sn_validation(self):
		if self.test_mode == config.TEST_MODE_HEAD:
			station_name = config.HEAD_TEST_STATION
		elif self.test_mode == config.TEST_MODE_MB:
			station_name = config.MB_TEST_STATION
		elif self.test_mode == config.TEST_MODE_UPGRADE:
			station_name = config.SOFTWARE_UPGRADE
		else:
			station_name = config.ATP_STATION
   			#station_name = config.SOFTWARE_UPGRADE
		result = foxconnservice.doGetUnitInfo(self.sn_number,station_name)
		self.foxconn_service_finished_signal.emit(result, self.sn_number)
		return

	def run(self):
		if self.thread_type == "sn_validation":
			self.start_sn_validation()
			return
		mGloableState=GlobalState()
		result_dict=mGloableState.get_test_result_dict(True)

		#head test mode upload test result
		if self.test_mode==config.TEST_MODE_HEAD:
			all_passed=self.mGlobal.head_card_test_result
			upload_data = {"test_data":"{} pass".format(config.TEST_MODE_HEAD)}
			station_name = config.HEAD_TEST_STATION
			result = foxconnservice.doReport(self.sn_number,all_passed,upload_data,station_name)
			self.foxconn_service_finished_signal.emit(result,"")
			return

		elif self.test_mode==config.TEST_MODE_MB:
			all_passed=self.mGlobal.mb_test_result
			station_name = config.MB_TEST_STATION
			upload_data = {}
			if all_passed:
				memery_cmd = 'echo $(($(getconf _PHYS_PAGES) * $(getconf PAGE_SIZE) / (1024)))'
				memery_size = helpers.get_answer_from_cmd(memery_cmd)
				upload_data["DDR_SIZE"]=memery_size
			else:
				for test in mb_test.Mb_Test.lst_of_all_tests:
					if not test.is_successful:
						upload_data[test.test_name] = False
			result = foxconnservice.doReport(self.sn_number,all_passed,upload_data,station_name)
			self.foxconn_service_finished_signal.emit(result,"")
			return
		elif self.test_mode == config.TEST_MODE_UPGRADE:
			print("software upgrade test mode upload start.......")
			all_passed = True
			robotName=helpers.get_robot_name()
			station_name = config.SOFTWARE_UPGRADE
			upload_data = {"test_data":"{} pass".format(config.SOFTWARE_UPGRADE)}
			result = foxconnservice.doReport(robotName,all_passed,upload_data,station_name)
			self.foxconn_service_finished_signal.emit(result,"")
			os.system("rm -rf /home/ninetripod/robot_config/test_result.txt")
			os.system("rm -rf /home/ninetripod/robot_config/name.txt")
			return 


		all_passed = True
		upload_data={}
		save_to_server_data={}
		for k, v in result_dict.items():
			if k==config.SMT_TEST:
			    v=config.TEST_RESULT_SUCCESS
			robox_version = config.ROBOX_VERSION + ":" + mGloableState.firmware_versions_dict[config.ROBOX_VERSION]
			tablet_wifi_address = "tablet_wifi_address" + ":" + mGloableState.mac_wifi_address.strip("\n")
			upload_data ={"test":"{} {}".format(tablet_wifi_address,robox_version)}
			
			# upload test data to server
			if k==config.ATP_HCAM_BASIC_TEST:
			    save_to_server_data[config.HEAD_TOF_VERSION]=mGloableState.firmware_versions_dict[config.HEAD_TOF_VERSION]
			elif k==config.LIDAR_SENSOR_NAME:
			    save_to_server_data[config.LIDAR_VERSION]=mGloableState.firmware_versions_dict[config.LIDAR_VERSION]
			elif k==config.ATP_CONNECTIONS_TEST and (not config.TEST_MODE_FORCE) and \
				mGloableState.firmware_versions_dict.has_key(config.LUCKY_STAR_TABLET_VER):
			    save_to_server_data[config.LUCKY_STAR_TABLET_VER]=mGloableState.firmware_versions_dict[config.LUCKY_STAR_TABLET_VER]
			elif k==config.ATP_TILT_TEST:
			    save_to_server_data[config.AUDIO_TILT_VERSION]=mGloableState.firmware_versions_dict[config.AUDIO_TILT_VERSION]
			elif k==config.ATP_BOTTOM_RANGE_FINDERS:
			    save_to_server_data[config.BOTTOM_ST_VERSION]=mGloableState.firmware_versions_dict[config.BOTTOM_ST_VERSION]
			elif k==config.ATP_MICROPHONE_TEST:
			    save_to_server_data[config.HEAD_VERSION]=mGloableState.firmware_versions_dict[config.HEAD_VERSION]
			elif  k==config.ATP_GCAM_BASIC_TEST:
			    save_to_server_data[config.BOTTOM_TOF_VERSION]=mGloableState.firmware_versions_dict[config.BOTTOM_TOF_VERSION]
			elif k==config.ATP_MB_IMU_TEST:
			    save_to_server_data[config.MB_VERSION]=mGloableState.firmware_versions_dict[config.MB_VERSION]
			#robox version
			elif k==config.ATP_DOCK_STATION_RECOGNITION:
			    save_to_server_data[config.ROBOX_VERSION]=mGloableState.firmware_versions_dict[config.ROBOX_VERSION]
			#wifi mac address
			elif k==config.ATP_MB_FAN_TEST:
			    save_to_server_data[config.WIFI_MAC_VAL]=mGloableState.mac_wifi_address.strip("\n")
				#save_to_server_data["serial_number"]=helpers.get_robot_name()
			#blutooth mac address
			elif k==config.ATP_BACKTRAY_RANGE_FINDERS:
			    save_to_server_data[config.BLUETOOTH_ADDRESS_VAL]=mGloableState.bluetooth_address.strip("\n")

			if v == config.TEST_RESULT_FAILED:
				all_passed = False

			print("k:{} v:{} allpassed:{}".format(k,v,all_passed))
			atp_test_result = False
		save_to_server_data["serial_number"]=helpers.get_robot_name()
		save_to_server_data["test_time"] = str(datetime.now())
		with open("/home/ninetripod/{}.json".format(helpers.get_robot_name()),'w') as f:
			json.dump(save_to_server_data, f, ensure_ascii=False, indent=4)
			f.close()
        #TODO change FTP folder
		os.system("cp /home/ninetripod/{}.json {}".format(helpers.get_robot_name(),config.DATA_COLLECT_TOP_WISE_SERVER_PATH))
		time.sleep(0.3)
		os.system("cp /home/ninetripod/robot_config/tfConfig.txt {}/{}.txt".format(config.TF_COLLECT_TOP_WISE_SERVER_PATH,helpers.get_robot_name()))
		print("save_to_server_data:{}".format(save_to_server_data))
		# update general status
		
		if all_passed and len(result_dict)==mGloableState.test_items_len:
			atp_test_result = True
		print("upload data:{}-{}".format(upload_data,atp_test_result))
		robotName=helpers.get_robot_name()
		station_name = config.ATP_STATION
		os.system("rm -rf /home/ninetripod/{}.json".format(helpers.get_robot_name()))
		result = foxconnservice.doReport(robotName,atp_test_result,upload_data,station_name)
		print "foxconn thread end - {}".format(result)
		self.foxconn_service_finished_signal.emit(result,"")
               
              
