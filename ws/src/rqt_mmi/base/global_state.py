
from utils import config, helpers
from operator import itemgetter
import os
from utils.helpers import singleton

# global state class, which is singleton
# just don't wanna read to write the robot config file all the time
@singleton
class GlobalState(object):
    def __init__(self):

        self.mic_pos_index = 0
        self.old_tf_dic = {}
        self.new_tf_dic = {}
        self.old_test_results_dict = {}
        self.new_test_results_dict = {}
        self.firmware_versions_dict={}


        self.tf_config_robot_file_path = "{}/{}".format(config.ROBOT_CONFIG_FOLDER_PATH, config.TF_CONFIG_FILE_NAME)
        self.tf_config_robot_file_backup_path = "{}/{}".format(config.TF_CONFIG_BACKUP_FILES_PATH, config.TF_CONFIG_FILE_NAME)
        self.load_tf_parameters()
        self.backup_tf_file()

        self.test_result_file_path = "{}/{}".format(config.ROBOT_CONFIG_FOLDER_PATH, config.TEST_RESULT_FILE_NAME)
        self.load_test_results()
        self.start_test_time=0
        self.back_angle=0
        self.front_angle=0

        self.head_card_test_result=False
        self.mb_test_result=False
        #self.head_card_sn=""
        #self.mb_sn=""
        self.mac_wifi_address=""
        self.bluetooth_address=""

        self.test_items_len=0
        self.lidar_type = 9999 #unknow type



    def backup_tf_file(self):
        # create the backup
        if not os.path.exists(config.TF_CONFIG_BACKUP_FILES_PATH):
            os.makedirs(config.TF_CONFIG_BACKUP_FILES_PATH)
        helpers.write_dictionary_to_text_file(self.tf_config_robot_file_backup_path, self.old_tf_dic)
    
    def load_tf_parameters(self):
        self.old_tf_dic = helpers.read_text_dictionary_file_into_dic(self.tf_config_robot_file_path)     
        self.new_tf_dic = self.old_tf_dic.copy()
        # self.new_tf_dic[config.TF_CONFIG_TILT_DEPTH_PITCH] = 0.06
        # self.new_tf_dic[config.TF_CONFIG_TILT_DEPTH_YAW] = -0.07
    def load_test_results(self):
        if not os.path.isfile(self.test_result_file_path):
            self.new_test_results_dict = {}
            self.old_test_results_dict = {}
            return None
            # raise Exception("File '{}' Not Found !".format(self.test_result_file_path))

        try:
            file_ob = open(self.test_result_file_path, 'r')
            lines = file_ob.readlines()
            self.old_test_results_dict = {}

            for line in lines:
                line = line.strip(" ;,\n")
                if line == "":
                    continue
                item = line.split("=")
                if len(item) != 2:
                    raise Exception("Invalid arguments in config {}".format(line))
                param = item[0]
                val = item[1]
                self.old_test_results_dict[param] = val

            file_ob.close()

        except Exception as ex:
            raise ex

        #ignore the test result of SMT test
        for key,value in self.old_test_results_dict.items():
            if key==config.SMT_TEST or key == "Tablet Connection":
                self.old_test_results_dict.pop(key)

        self.new_test_results_dict = self.old_test_results_dict.copy()

    def get_lidar_cali_data(self, is_new):
        keys = ["base_laser_yaw"]
        if is_new:
            return {key:self.new_tf_dic[key] for key in keys}
        else:
            return {key:self.old_tf_dic[key] for key in keys}

    def get_ground_camera_cali_data(self, is_new):
        keys = ["base_groundCam_roll","base_groundCam_yaw"]
        if is_new:
            return {key:self.new_tf_dic[key] for key in keys}
        else:
            return {key:self.old_tf_dic[key] for key in keys}

    def get_head_tof_camera_cali_data(self, is_new):
        keys = ["tilt_depth_cam_yaw","tilt_depth_cam_pitch"]
        if is_new:
            return {key:self.new_tf_dic[key] for key in keys}
        else:
            return {key:self.old_tf_dic[key] for key in keys}

    def get_hrgb_camera_cali_data(self):
        keys=["is_rgb_flipped","is_rgb_mirrored"]
        self.robot_params_dic = helpers.read_text_dictionary_file_into_dic(config.ROBOT_PARAMS_FILE_PATH)
        return {key:self.robot_params_dic[key] for key in keys}

    def get_ground_camera_cali_data_by_keys(self, is_new,key):
        #keys = ["base_groundCam_roll","base_groundCam_yaw"]
        if is_new:
            return self.new_tf_dic[key]
        else:
            return self.old_tf_dic[key]

    def get_head_tof_camera_cali_data_by_keys(self, is_new,key):
        #keys = ["tilt_depth_cam_yaw","tilt_depth_cam_pitch"]
        if is_new:
            return self.new_tf_dic[key]
        else:
            return self.old_tf_dic[key]

    def get_hrgb_camera_cali_data_by_keys(self,key):
        #keys=["is_rgb_flipped","is_rgb_mirrored"]
        self.robot_params_dic = helpers.read_text_dictionary_file_into_dic(config.ROBOT_PARAMS_FILE_PATH)
        return self.robot_params_dic[key]
    
    def get_lidar_cali_data_by_keys(self, is_new,key):
        #keys = ["base_laser_yaw"]
        if is_new:
            return self.new_tf_dic[key]
        else:
            return self.old_tf_dic[key]


    def get_tilt_cali_data(self):
        pass
    
    def get_motherboard_tof_cali_data(self):
        pass
    
    def get_motherboard_imu_cali_data(self):
        pass

    def get_calibration_data(self, test_name, is_new):
        if test_name==config.ATP_HRGB_BASIC_TEST_METHOD_SUNNY:
            return self.get_hrgb_camera_cali_data()
        elif test_name == config.LIDAR_SENSOR_NAME:
            return self.get_lidar_cali_data(is_new)
        elif test_name == config.GROUNDCAM_SENSOR_NAME:
            return self.get_ground_camera_cali_data(is_new)
        elif test_name == config.HEADCAM_SENSOR_NAME:
            return self.get_head_tof_camera_cali_data(is_new)
        else:
            return 

    def get_test_result(self, test_name, is_new):
        if is_new:
            if test_name in self.new_test_results_dict.keys():
                return self.new_test_results_dict[test_name]
            else:
                return config.TEST_RESULT_UNKNOWN
        else:
            if test_name in self.old_test_results_dict.keys():
                return self.old_test_results_dict[test_name]
            else:
                return config.TEST_RESULT_UNKNOWN

    def save_calib_data(self):
        # save the new data to file
        helpers.write_dictionary_to_text_file(self.tf_config_robot_file_path, self.new_tf_dic)

    def save_calib_lidar_data_angle(self,angle_dic):
        angle_data_result_file_path="{}/{}".format(config.ROBOT_CONFIG_FOLDER_PATH, config.ANGLE_DATA_LIDAR_FILE_NAME)
        helpers.write_dictionary_to_text_file(angle_data_result_file_path,angle_dic)


    def save_test_result(self):
        try:
            file_ob = open(self.test_result_file_path,'w+')
            '''
            for key,value in self.new_test_results_dict.iteritems():
                file_ob.write("{}={};\n".format(key, value))'''
            for key in self.new_test_results_dict.keys():
                file_ob.write("{}={};\n".format(key, self.new_test_results_dict[key]))
            file_ob.close()
        except Exception as ex:
            print ex.message
            raise Exception("Error Writing To Text File : {}".format(self.test_result_file_path))

    def get_test_result_dict(self,is_new):
        if is_new:
            return self.new_test_results_dict
        else:
            return self.old_test_results_dict
    
    def get_test_result_tf_dict(self,is_new):
        if is_new:
            return self.new_tf_dic
        else:
            return self.old_tf_dic

    def getGroundSelfPhaseVal(self):
        phase_value=0
        if os.path.exists(config.GROUND_CAM_SELF_PHASE_FILE_PATH):
            file_ob = open(config.GROUND_CAM_SELF_PHASE_FILE_PATH, 'r+')
            phase_value = file_ob.read()
            phase_value = phase_value.strip('\n')
        return phase_value
