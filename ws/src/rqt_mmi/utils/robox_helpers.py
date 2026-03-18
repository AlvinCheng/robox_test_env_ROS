from time import sleep
import time
from generic_lib.msg import nodeCommand, std_msgs, mbAdvanceStatus
from sensor_msgs.msg import LaserScan
from utils import config
from utils.helpers import singleton
from utils.zmq_publisher import zmqPublisher
from utils.zmq_subscriber import zmqSubscriber
import subprocess
from utils import helpers
import os
from generic_lib.msg import tiltTo, tiltAdvanceStatus, SolidAnimation
import datetime
import numpy as np

@singleton
class RoboxHelpers:

    SCAN_TILT_ANGLE_RETRIES=5
    TILT_ERROR_VALUE = -100
    ANGLE_SET_RETIES = 5   
    def __init__(self):
        self.sysCommand_publisher = zmqPublisher(config.TOPIC_SYSCOMMAND, nodeCommand)
        #self.lidar_speed_percent_publisher = zmqPublisher(config.TOPIC_LIDAR_SPEED_PERCENT_ATP, std_msgs.msg.UInt32)
        self.lidarRPM_publisher = zmqPublisher(config.TOPIC_LIDAR_SPEED_RPM_ATP, std_msgs.msg.UInt32)
        # self.head_sub = zmqSubscriber("Head/advanceStatus", headStatus, self.head_version_callback)
        # self.tilt_sub = zmqSubscriber("Tilt/advance_status", tiltAdvanceStatus, self.tilt_version_callback)
        self.base_advance_status_sub =zmqSubscriber("/Tilt/advance_status", tiltAdvanceStatus, self.base_tilt_callback)
        self.equalizer_pub = zmqPublisher(config.TILT_EQUALIZER_TOPIC, std_msgs.msg.String)       
        self.mdb_sub = zmqSubscriber("/Motherboard/mbAdvanceStatus", mbAdvanceStatus, self.motherbd_version_callback)
        self.mscam_sub = zmqSubscriber(config.SCAM_TOPIC, LaserScan, self.lidar_scam_callback)
        self.tilt_pub = zmqPublisher(config.TOPIC_TILT_RELATIVE_ANGLE_ATP, tiltTo)     
        self.led_pub_solid = zmqPublisher(config.TOPIC_LED_SOLID_ATP, SolidAnimation)

        self.lidar_feedback_speed_rpm = 0
        self.bluesea_lidar_rpm = 0
        self.cur_tilt_angle = 0
        #self.mGlobal = GlobalState()
        self.ground_camera_type = self.getGroundTOFCameraType()
        



    def set_head_led_color(self, color):
        msg = SolidAnimation()
        msg.background = color
        msg.msec = 2
        self.led_pub_solid.publish(msg)

    def set_tilt_equalizer(self, equalizer_mode):
        if self.equalizer_pub:
            self.equalizer_pub.publish(std_msgs.msg.String(equalizer_mode))
            sleep(0.8)
            #self.equalizer_pub.stop_publishing()
        else:
            print("equlizer pub is NONE")

    def pub_sys_command(self, command_str, sub_command_str=""):
        node_command = nodeCommand()
        node_command.to_node = "All Nodes"
        node_command.command = command_str
        node_command.subCommand = sub_command_str
        print node_command
        self.sysCommand_publisher.publish(node_command)

    def motherbd_version_callback(self, msg):
        pass
        #self.lidar_feedback_speed_rpm = msg.lidarSpeedFeedbackRPM

    def check_lidar_speed(self):
        SCAN_LIDAR_SPEED_RETRIES = 30
        counter_scan_lidar_speed = 0

        while counter_scan_lidar_speed < SCAN_LIDAR_SPEED_RETRIES:
            #self.lidar_speed_percent_publisher.publish(std_msgs.msg.UInt32(target_lidar_speed_percent))
            sleep(1)
            if self.getLidarType() == config.LIDAR_TYPE_YDLIDAR:
                print "lidar_feedback_speed_rpm:{}".format(self.lidar_feedback_speed_rpm)
                if abs(self.lidar_feedback_speed_rpm - config.LIDAR_SPEED_YD_RPM) < config.TARGET_LIDAR_RPM_THRESHOLD:
                    return True
                else:
                    counter_scan_lidar_speed += 1

            if self.getLidarType() == config.LIDAR_TYPE_BLUESEA_50C:
                print "bluesea_lidar_rpm:{}".format(self.bluesea_lidar_rpm)   
                if abs(self.bluesea_lidar_rpm - config.LIDAR_SPEED_BLUESEA_RPM) < config.TARGET_LIDAR_RPM_THRESHOLD:
                    return True
                else:
                    counter_scan_lidar_speed += 1
        return False

    def stop_command_parser_nodes(self):
        command="killall command_parser_node"
        process=subprocess.Popen(command, stdout=subprocess.PIPE,shell=True)

    def stop_robot_manager_nodes(self):
        command="killall robot_manager_node"
        process=subprocess.Popen(command, stdout=subprocess.PIPE,shell=True)

    def kill_robot_nodes(self,node_name):
        command="killall {}".format(node_name)
        process=subprocess.Popen(command, stdout=subprocess.PIPE,shell=True)

    def check_app_installment_status(self,android_serial,package_name):
        command = "adb -s {} shell pm list package |grep {}".format(android_serial,package_name)
        adb_output = helpers.get_answer_from_cmd(command)
        print "check_app_installment_status:{}".format(adb_output)
        if config.ANDROID_TOOLS_PACKAGE_NAME in adb_output:
            return True
        return False

    def launch_ground_tof_nodes(self):
        self.kill_inmotion_sdk_progresses()
        command = 'source /home/ninetripod/workspace/Robox/ROS/ws/devel/setup.bash;taskset -c 0,1,2 rosrun ground_camera_pub ground_camera_pub_node;'
        terminal = ['xterm', '-e', 'cd {}; {}'.format(config.ROS_WS_FOLDER, command)]
        process = subprocess.Popen(terminal, stdout=subprocess.PIPE, stderr=subprocess.PIPE, stdin=subprocess.PIPE)
        time.sleep(4)

    def launch_head_tof_nodes(self):
        
        depth_track_exists=self.checkProcExists("depth")
        dynamic_tracking_exist=self.checkProcExists("dynamic_track")

        print "depth_track_exists:{}---dynamic_tracking_exist:{}".format(depth_track_exists,dynamic_tracking_exist)
        
        if not depth_track_exists:
            command = 'source /home/ninetripod/workspace/Robox/ROS/ws/devel/setup.bash;taskset -c 2,3 rosrun depth depth_node;'
            terminal = ['xterm', '-e', 'cd {}; {}'.format(config.ROS_WS_FOLDER, command)]
            print "terminal command:{}".format(terminal)
            process = subprocess.Popen(terminal, stdout=subprocess.PIPE, stderr=subprocess.PIPE, stdin=subprocess.PIPE) 
        
        if not dynamic_tracking_exist:
            command = 'source /home/ninetripod/workspace/Robox/ROS/ws/devel/setup.bash;taskset -c 0,1,2 rosrun dynamic_tracking dynamic_tracking_node;'
            terminal = ['xterm', '-e', 'cd {}; {}'.format(config.ROS_WS_FOLDER, command)]
            print "terminal command:{}".format(terminal)
            process = subprocess.Popen(terminal, stdout=subprocess.PIPE, stderr=subprocess.PIPE, stdin=subprocess.PIPE)
          
        time.sleep(2)

    def launch_motherboard_nodes(self):
        command = 'source /home/ninetripod/workspace/Robox/ROS/ws/devel/setup.bash;killall motherboard_node;rosrun motherboard motherboard_node;'
        terminal = ['xterm', '-e', 'cd {}; {}'.format(config.ROS_WS_FOLDER, command)]
        process = subprocess.Popen(terminal, stdout=subprocess.PIPE, stderr=subprocess.PIPE, stdin=subprocess.PIPE)
        time.sleep(4)

    def checkProcExists(self,process_name):
        return process_name in helpers.get_answer_from_cmd("ps -A")

    def kill_inmotion_sdk_progresses(self):
        os.system('echo {}|sudo -S pkill -9 inmotion_cmd_*'.format(config.SUDO_PASSWORD))

    
    def stop_head_tof_nodes(self):
        self.kill_inmotion_sdk_progresses()
        command="killall depth_node"
        process=subprocess.Popen(command, stdout=subprocess.PIPE,shell=True)

    def stop_ground_tof_nodes(self):
        self.kill_inmotion_sdk_progresses()
        command="killall ground_camera_pub_node"
        process=subprocess.Popen(command, stdout=subprocess.PIPE,shell=True)
        
    def stop_camer_driver_test_nodes(self):
        self.kill_inmotion_sdk_progresses()
        command="killall -9 camera_driver_test"
        process=subprocess.Popen(command, stdout=subprocess.PIPE,shell=True)

    def getLatestLogFile(self,log_file_dir_path):
        latest_file_name=""
        file_lst = os.listdir(log_file_dir_path)
        file_lst.sort(key=lambda fn: os.path.getmtime(log_file_dir_path + fn) if not os.path.isdir(log_file_dir_path + fn) else 0)
        d = datetime.datetime.fromtimestamp(os.path.getmtime(log_file_dir_path + file_lst[-1]))
        latest_file_name=file_lst[-1]
        return latest_file_name

    def setLidar_speed_rpm_percent(self,percent):
        pass

    def validate_tfconfig(self):
        try:
            validation_tf_dic = helpers.read_text_dictionary_file_into_dic(config.TF_CONFIG_VALIDATION_FILE_PATH)
            robot_new_tf_dic = helpers.read_text_dictionary_file_into_dic(config.TF_CONFIG_FILE_PATH)
            for key in validation_tf_dic.keys():
                if self.ground_camera_type == config.GROUND_ORBBEC_TOF_CAMERA_TYPE:
                    if key not in [config.TF_CONFIG_ANGLE_OFFSET,config.TF_CONFIG_TILT_DEPTH_YAW,config.TF_CONFIG_TILT_DEPTH_PITCH,\
                    config.TF_CONFIG_BASE_GROUNDCAM_YAW,config.TF_CONFIG_BASE_GROUNDCAM_ROLL,"base_wheel_x","base_laser_z","base_range_right_pitch",\
                        "base_range_right_roll","base_range_left_pitch","base_range_left_roll","tilt_depth_cam_y","tilt_rgb_cam_x","base_groundCam_pitch","base_groundCam_z","base_groundCam_y","tilt_depth_cam_y","tilt_depth_cam_yaw","tilt_depth_cam_pitch"]:
                        if robot_new_tf_dic[key]!=validation_tf_dic[key]:
                            print "robot_new_tf_dic key:{} value:{}".format(key,robot_new_tf_dic[key])
                            print "validation_tf_dic key:{} value:{}".format(key,validation_tf_dic[key])
                            return False
                else:
                    if key not in [config.TF_CONFIG_ANGLE_OFFSET,config.TF_CONFIG_TILT_DEPTH_YAW,config.TF_CONFIG_TILT_DEPTH_PITCH,\
                    config.TF_CONFIG_BASE_GROUNDCAM_YAW,config.TF_CONFIG_BASE_GROUNDCAM_ROLL,"base_wheel_x","base_laser_z","base_range_right_pitch",\
                        "base_range_right_roll","base_range_left_pitch","base_range_left_roll","tilt_depth_cam_y","tilt_rgb_cam_x"]:
                        if robot_new_tf_dic[key]!=validation_tf_dic[key]:
                            print "robot_new_tf_dic key:{} value:{}".format(key,robot_new_tf_dic[key])
                            print "validation_tf_dic key:{} value:{}".format(key,validation_tf_dic[key])
                            return False
        except Exception as ex:
            print(ex)
            return False
        return True

    def set_tilt_ang(self, target_tilt_ang):
        set_tilt_angle_success =True
        cur_tilt_angle_avarage =-100   
        set_retries = self.ANGLE_SET_RETIES     
        #failed try again
        while set_retries > 0 and abs(cur_tilt_angle_avarage - target_tilt_ang) > 10:   
            cur_tilt_angle_avarage =self.scanCurrentTiltAngle()
            print "Retry set tilt ang: {} desired - {}, current - {}".format(set_retries, target_tilt_ang, cur_tilt_angle_avarage)         
            if cur_tilt_angle_avarage==self.TILT_ERROR_VALUE: 
                continue
            relative_tilt_ang=target_tilt_ang-cur_tilt_angle_avarage                         
            self.publishRelTiltAngle(relative_tilt_ang)   
            sleep(1)
            cur_tilt_angle_avarage =self.scanCurrentTiltAngle()
            set_retries -= 1  

        #tilt angle set timeout
        if set_retries ==0:
            set_tilt_angle_success = False

        return set_tilt_angle_success


    def publishRelTiltAngle(self,relative_tilt_ang):
        msg = tiltTo()
        msg.cmd_str=""
        msg.velocity= 5000 # for regular speed
        msg.degrees=relative_tilt_ang
        self.tilt_pub.publish(msg)

    def scanCurrentTiltAngle(self):
        #collect 10 msg
        counter_scan_tilt_angle=0
        cur_tilt_angles_lst =[]
        cur_tilt_angle =self.TILT_ERROR_VALUE
        while counter_scan_tilt_angle<self.SCAN_TILT_ANGLE_RETRIES:
            sleep(0.25)
            counter_scan_tilt_angle +=1
            cur_tilt_angles_lst.append(self.cur_tilt_angle)
            print "cur_tilt_angle:{}".format(self.cur_tilt_angle)
        if abs(max(cur_tilt_angles_lst)-min(cur_tilt_angles_lst)) < 3:
            #tilt angle is stable
            cur_tilt_angle = np.mean(cur_tilt_angles_lst)
        else:
            print "fail to get the current angle"
        return cur_tilt_angle

    def base_tilt_callback(self, msg):
        self.cur_tilt_angle = msg.TiltAngle
        
    def getGroundTOFCameraType(self):
        command = "lsusb"
        devices_info = helpers.get_answer_from_cmd(command)
        #print "camerainfo:{}".format(camerainfo)
        #split info according to '\n'
        devices_info_lines = devices_info.split('\n')
        for device_info in devices_info_lines:
            print "device_info:{}".format(device_info)
            if config.HEAD_CAMERA_BUS_NO_INFO not in device_info and (config.ORBBEC_TOF_CAMERA_VENDOR in device_info or config.ORBBEC_TOF_NEW_CAMERA_VENDOR in device_info):
                print "GROUND_ORBBEC_TOF_CAMERA_TYPE"
                return config.GROUND_ORBBEC_TOF_CAMERA_TYPE
        return config.GROUND_INMOTION_TOF_CAMERA_TYPE

    def getHeadTOFCameraType(self):
        command = "lsusb"
        devices_info = helpers.get_answer_from_cmd(command)
        #split info according to '\n'
        devices_info_lines = devices_info.split('\n')
        for device_info in devices_info_lines:
            print "device_info:{}".format(device_info)
            if config.HEAD_CAMERA_BUS_NO_INFO in device_info and (config.ORBBEC_TOF_CAMERA_VENDOR in device_info or config.ORBBEC_TOF_NEW_CAMERA_VENDOR in device_info):
                print "HEAD_ORBBEC_TOF_CAMERA_TYPE"
                return config.HEAD_ORBBEC_TOF_CAMERA_TYPE
        return config.HEAD_INMOTION_TOF_CAMERA_TYPE

    def getHeadRGBCameraType(self):
        command = "lsusb"
        devices_info = helpers.get_answer_from_cmd(command)
        #split info according to '\n'
        devices_info_lines = devices_info.split('\n')
        for device_info in devices_info_lines:
            print "device_info:{}".format(device_info)
            if config.HEAD_CAMERA_BUS_NO_INFO in device_info and (config.ORBBEC_RGB_CAMERA_VENDOR in device_info or config.ORBBEC_RGB_NEW_CAMERA_VENDOR in device_info):
                print "HEAD_ORBBEC_RGB_CAMERA_TYPE"
                return config.HEAD_ORBBEC_RGB_CAMERA_TYPE
        return config.HEAD_OTHERS_RGB_CAMERA_TYPE

    def getLidarType(self):
        lidar_type = helpers.read_string_from_file(config.LIDAR_TYPE_FILE_PATH)
        print "current lidar type:{}".format(lidar_type)
        return lidar_type

    def lidar_scam_callback(self, scam_msg):
        self.bluesea_lidar_rpm = int(60/scam_msg.scan_time)

    def getGroundCameraBusID(self):
        command = "lsusb"
        devices_info = helpers.get_answer_from_cmd(command)
        #split info according to '\n'
        devices_info_lines = devices_info.split('\n')
        for device_info in devices_info_lines:
            if config.HEAD_CAMERA_BUS_NO_INFO not in device_info and (config.ORBBEC_TOF_CAMERA_VENDOR in device_info  or config.ORBBEC_TOF_NEW_CAMERA_VENDOR in device_info):
                busID = device_info.split()[1]
                return int(busID)