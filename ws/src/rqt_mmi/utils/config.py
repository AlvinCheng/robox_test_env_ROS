#!/usr/bin/env python
#encoding: utf-8
import getpass

import os


PACKAGE = "temi_atp"

SUDO_PASSWORD = 'Algo!@Robo#\$01%10^18'
USERNAME = getpass.getuser()

TEST_MODE_FACTORY = "factory mode"
TEST_MODE_OFFICE = "office mode"
TEST_MODE_MB = "motherboard mode"
TEST_MODE_HEAD = "head mode"
TEST_MODE_REPAIR = "repair mode"
TEST_MODE_DEBUG = "debug mode"
TEST_MODE_UDISK_OFFLINE = "udisk_offline mode"
TEST_MODE_FORCE = False
AUTO_TEST = False
TEST_MODE_TOP_GROUND_TF_CALIBRATION = "top_ground camera mode"
U_disk_floder = ""
TEST_MODE = TEST_MODE_FACTORY
TEST_MODE_UPGRADE = "software upgrade mode"

# Firmware Files
ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LATEST_FIRMWARE_DIR = os.path.join(ROOT_DIR, 'resource/latest_fws')
#------------------------------------------------------------------------------------------
#PROJECT_CONFIGURATIONS
# ------------------------------------------------------------------------------------------
ROBOT_NAME_FILE_PATH = "/home/{}/robot_config/name.txt".format(USERNAME)
ROBOT_MODEL_FILE_PATH = "/home/{}/robot_config/model".format(USERNAME)
YDLIDAR_SCAN_FILE_PATH = "/tmp/ydldiar_scan.txt"

ROBOT_PARAMS_FILE_NAME = "robotParams.txt"
TF_CONFIG_FILE_NAME = "tfConfig.txt"
ROBOT_CONFIG_FOLDER_PATH = "/home/{}/robot_config".format(USERNAME)

TOPIC_LIDAR_SPEED_PERCENT_ATP = '/Motherboard/lidar_speed_percent_atp'
TOPIC_LIDAR_SPEED_RPM_ATP = "/Motherboard/lidar_speed_rpm_atp"
TOPIC_LIDAR_SPEED_PERCENT = '/Motherboard/lidar_speed_percent'
TOPIC_TILT_ANGLE = '/Tilt/set_angle'
TOPIC_TILT_RELATIVE_ANGLE_ATP = '/Tilt/set_angle_relative_atp'
TOPIC_TILT_RELATIVE_ANGLE = '/Tilt/set_angle_relative'

TOPIC_SYSCOMMAND = "/syscommand"

TEST_RESULT_FILE_NAME = "test_result.txt"
TF_CONFIG_BACKUP_FILES_PATH = "{}/backup".format(ROBOT_CONFIG_FOLDER_PATH)
TF_CONFIG_VALIDATION_FILE_PATH = os.path.join(
    ROOT_DIR, 'resource/robot_tfconfig_validation.txt')
OBJECTS_CSV_FILE_PATH = os.path.join(
    ROOT_DIR, 'resource', "objects_in_space.csv")
ANGLE_DATA_LIDAR_FILE_NAME = "lidar_angle.txt"
OBJECTS_CSV_FILE_OFFICE_PATH = os.path.join(
    ROOT_DIR, 'resource', "objects_in_space_office.csv")
PROGRAM_VERSION_PATH = os.path.join(ROOT_DIR, 'version.txt')
# STOP_ROBOT_SCRIPT_PATH = "/home/{}/workspace/Robox/ROS/temi_setup/stop_robot.sh".format(
#     USERNAME)
STOP_ROBOT_SCRIPT_PATH = os.path.join(
    ROOT_DIR, 'scripts/robotKill.sh; sleep 3')

ATP_CONNECTIONS_TEST = "Connections"
ATP_TILT_TEST = "TILT"
ATP_BOTTOM_RANGE_FINDERS = "Bottom Range Finders"
ATP_BACKTRAY_RANGE_FINDERS = "Back Tray Range Finders"
ATP_GCAM_BASIC_TEST = "GroundCam Distance"
ATP_HCAM_BASIC_TEST = "HeadCam Distance"
ATP_HRGB_BASIC_TEST_ORRBEC = "Orbbec Head RGB Test"
ATP_HRGB_BASIC_TEST_METHOD_SUNNY = "METHOD_SUNNY Head  RGB Test"
ATP_GRGB_BASIC_TEST = "Ground RGB Test"
ATP_TABLET_CAMERAS_TEST = "Tablet RGB Cameras"
ATP_ENCODERS_TEST = "Encoders"
ATP_SPEAKERS_TEST = "Speakers"
ATP_MICROPHONE_TEST = "MIC Array"
ATP_AUTO_RUN_TEST = "AUTO RUN"
LIDAR_SENSOR_NAME = "Lidar"
GROUNDCAM_SENSOR_NAME = "GroundCamTF"
HEADCAM_SENSOR_NAME = "HeadCamTF"
ATP_WIRELESS_TEST = "Wireless Charger"
ATP_BALANCE_TEST = "SIM CARD EJECTOR"
GROUND_CAM_FLOOR_CALIBRATION = "GroundCam Calibration"
APT_DOCK_CHARGER = "HOME BASE Charger"
ATP_MB_IMU_TEST = "Motherboard IMU"
ATP_DOCK_STATION_RECOGNITION = "HOME BASE Detection"
ATP_HEAD_LED_TEST = "HeadLED"
ATP_HEAD_BUTTON_TEST = "HeadButton"
ATP_TABLET_TESTS = "Tablet Tests"
GROUNDCAM_OBSTACLE_DETECT_TEST = "Ground OBS Test"
ATP_MB_FAN_TEST = "MB Fan test"
ATP_CLIFF_SNESOR_CALIBRATION = "Cliff Sensor Calibration"
ATP_VOLTAGE_POWER_TEST = "12V power test"
_TEST_ITEMS = [
    ATP_CONNECTIONS_TEST,
    ATP_BOTTOM_RANGE_FINDERS,
    LIDAR_SENSOR_NAME,
    ATP_DOCK_STATION_RECOGNITION,
    ATP_HEAD_BUTTON_TEST,
    ATP_MB_FAN_TEST,
    ATP_TILT_TEST,
    ATP_HCAM_BASIC_TEST,
    ATP_GCAM_BASIC_TEST,
    ATP_HEAD_LED_TEST,
    ATP_BACKTRAY_RANGE_FINDERS,
    #ATP_HRGB_BASIC_TEST,
    ATP_SPEAKERS_TEST,
    #ATP_MICROPHONE_TEST,
    HEADCAM_SENSOR_NAME,
    ATP_TABLET_TESTS,
    ATP_MICROPHONE_TEST,
    ATP_ENCODERS_TEST,
    ATP_BALANCE_TEST,
    # ATP_WIRELESS_TEST,
    APT_DOCK_CHARGER,
    ATP_MB_IMU_TEST,

    GROUND_CAM_FLOOR_CALIBRATION
]

_TEST_ITEMS_TOP_GROUND_TOF = [
    ATP_CONNECTIONS_TEST,
    ATP_GCAM_BASIC_TEST,
    GROUND_CAM_FLOOR_CALIBRATION,
    ATP_TILT_TEST,
    ATP_HCAM_BASIC_TEST,
    HEADCAM_SENSOR_NAME
]

_TEST_ITEMS_SOFTWARE_UPGRADE = [
    ATP_CONNECTIONS_TEST,
    ATP_BALANCE_TEST
]

# SECTION STATUS
# SECTION_TESTING = 1
SECTION_TESTING = 2
# SECTION_TEST_END = 3
SECTION_WAIT_USER_INPUT = 3
SECTION_CALIBRATING = 4
SECTION_CALIBRATE_END = 5
SECTION_END = 6
SECTION_WAIT_USER_INPUT2 = 7

TEST_RESULT_FAILED = 'Failed'
TEST_RESULT_SUCCESS = 'Passed'
TEST_RESULT_UNKNOWN = 'not tested'

TEST_MIC_CMD_1 = "test_mic 1"
TEST_MIC_CMD_2 = "test_mic 2"
TEST_MIC_CMD_3 = "test_mic 3"
TEST_MIC_CMD_4 = "test_mic 4"


PRINT_LOG = False
READ_OBJECTS_FROM_CSV_FILE = True
HOME_FOLDER = os.path.expanduser('~')

#nodes_names
CALIBRATE_SENSORS_NODE_NAME = 'calibrate_sensors'
GROUND_CAMERA_NODE_NAME = 'ground_camera_pub_node'
HEAD_CAMERA_NODE_NAME = 'depth_track_node'


#topics_names
SCAM_TOPIC = "/scam"
ODOM_MSG_TOPIC = 'odom'
GROUND_CAMERA_POINT_CLOUD_TOPIC = "ground_camera_point_cloud"
HEAD_CAMERA_POINT_CLOUD_TOPIC = '/head_camera_point_cloud'
SET_RELATIVE_POSITION_TOPIC = "Motherboard/set_relative_position"
TF_TOPIC = 'tf'
#Frames

BASE_LINK_FRAME = '/base_link'
WHEELS_FRAME = 'center_of_rotation_link'

TF_CONFIG_FILE_PATH = "{}/{}".format(ROBOT_CONFIG_FOLDER_PATH,
                                     TF_CONFIG_FILE_NAME)
ROBOT_PARAMS_FILE_PATH = "{}/{}".format(
    ROBOT_CONFIG_FOLDER_PATH, ROBOT_PARAMS_FILE_NAME)

ROBOX_FOLDER = os.path.join(HOME_FOLDER, "workspace", "Robox")
ROS_FOLDER = os.path.join(ROBOX_FOLDER, "ROS")
ROS_WS_FOLDER = os.path.join(ROS_FOLDER, "ws")

IMAGE_VERSION_FILE_PATH = '/home/%s//Desktop/Image_Version' % (USERNAME)
BAG_FILES_FOLDER = '/home/%s/bagFiles/' % (USERNAME)
BAG_FILES_PATH = os.path.join(BAG_FILES_FOLDER, PACKAGE)
AUTOMATION_FOLDER_PATH = "/home/%s/automation/" % (USERNAME)
PROJECT_PATH = "%s/%s/" % (AUTOMATION_FOLDER_PATH, PACKAGE)
PYTHON_FILES_PATH = ROS_WS_FOLDER + \
    "/src/%s/src/" % (CALIBRATE_SENSORS_NODE_NAME)

DATA_COLLECT_TOP_WISE_SERVER_PATH = "/mnt/FactoryShare/temi_share/data_collect/test_data"
TF_COLLECT_TOP_WISE_SERVER_PATH = "/mnt/FactoryShare/temi_share/data_collect/tf"
MB_GPU_FREQ_PATH = "/sys/devices/platform/ff9a0000.gpu/devfreq/ff9a0000.gpu"

SDK_HEAD_CAM_EXAMPLE_FILE_NAME = "inmotion_head_cam_sdk"
SDK_GROUND_CAM_EXAMPLE_FILE_NAME = "inmotion_ground_cam_sdk"
UPGRADE_GROUND_CAM_FILE_NAME = "inmotion_upgrade_tool"
SDK_HEAD_CAM_EXAMPLE_FILE_PATH = os.path.join(
    ROOT_DIR, 'scripts', SDK_HEAD_CAM_EXAMPLE_FILE_NAME)
SDK_GROUND_CAM_EXAMPLE_FILE_PATH = os.path.join(
    ROOT_DIR, 'scripts', SDK_GROUND_CAM_EXAMPLE_FILE_NAME)
UPGRADE_GROUND_CAM_FILE_PATH = os.path.join(
    ROOT_DIR, 'scripts', UPGRADE_GROUND_CAM_FILE_NAME)
INMOTION_TOOL_FILE_PATH = os.path.join(
    ROOT_DIR, 'scripts', "inmotion_cmd_tool")
SDK_ORBBEC_CAM_FILE_PATH = os.path.join(
    ROOT_DIR, 'scripts', "orbbec_camera_test_node")


SDK_ORBBEC_NES_CAM_FILE_PATH = os.path.join(
    ROS_WS_FOLDER, 'devel/lib/camera_drv_lib', "camera_driver_test")

YES_LIST = ['y', 'ok', 'yes']
QUIT_LIST = ['no', 'exit', 'quit', 'q', 'n', 'bye', 'cancel']

NUM_OF_DASHES = 70


# ----------------------------------------------------------------------------------------------------
# CALIBRATE SENSORS PARAMETERS
#----------------------------------------------------------------------------------------------------

CONST_2_PI_RAD = 6.283185307
CONST_PI_RAD = 3.141592653589

DIGITS_TO_ROUND = 4
BIG_ANGLE_NEED_TO_NORMALIZE = 5.5

LOGS_BACKUP_FOLDER_PATH = "{}/All Logs/".format(PROJECT_PATH)
LOGS_TILT_NODE_DIR = "/home/{}/logs/tilt/".format(USERNAME)

TF_CONFIG_ANGLE_OFFSET = "base_laser_yaw"
TF_CONFIG_TILT_DEPTH_YAW = "tilt_depth_cam_yaw"
TF_CONFIG_TILT_DEPTH_PITCH = "tilt_depth_cam_pitch"
TF_CONFIG_BASE_GROUNDCAM_YAW = "base_groundCam_yaw"
TF_CONFIG_BASE_GROUNDCAM_PITCH = "base_groundCam_pitch"
TF_CONFIG_BASE_GROUNDCAM_ROLL = "base_groundCam_roll"
TF_CONFIG_BASE_GROUNDCAM_Z = "base_groundCam_z"
TF_CONFIG_TILT_DEPTH_X = "tilt_depth_cam_x"

TF_CONFIG_TILT_DEPTH_YAW = "tilt_depth_cam_yaw"
TF_CONFIG_TILT_DEPTH_PITCH = "tilt_depth_cam_pitch"
IS_RGB_FLIPPED = "is_rgb_flipped"
IS_RGB_MIRRORED = "is_rgb_mirrored"
CYL_TURN_NAME = "Turn_Cylinder"
CYL_BACK_LEFT_NAME = "Back_Left"
CYL_BACK_RIGHT_NAME = "Back_Right"
CYL_BIG_HEAD_CYL_NAME = "Big_Head_Cyl"
CYL_SMALL_LEFT_NAME = "Small_Left"
CYL_SMALL_GROUND_NAME = "Small_Ground_Cyl"
FRONT_WALL_NAME = "Front_Wall"
MIN_DIST_FROM_OTHER_OBJECTS = 0.2
STD_ERROR_THRESH = 0.2
DISTANCE_ERROR_THRESHOLD = 0.06  # comparing test results
DOCK_STATION_DISTANCE_ERROR_THRESHOLD = 0.1  # comparing test results
CYL_RECOGNITION_PERCENT_THRESH = 10
ANGLE_IDX_ERROR_THRESH = 10  # check these indexes when searching for cyl
ANGLE_IDX_ERROR_THRESH_BLUESEA = 15
ANGLE_IDX_ERROR_THRESH_DOCK_STATION = 20
MAX_INTENSITY_THRESHOLD = 80
MIN_WIDTH_TOLERANCE_INTENSITY = 5
MAX_WIDTH_TOLERANCE_INTENSITY = 7

# for lidar horizontal angle test setup
CYL_TURN_ANGLE_DIST = 134  # height 22cm
CYL_SMALL_LEFT_ANGLE_DIST = 250  # height 22cm

#-------------------------------------------
#LIDAR CALIBRATION
#-------------------------------------------
CALIBRATE_WITH_INTENSITIES = False

ANGLE_OFFSET = 2.44

#LIDAR_FREQUENCY_RPM = 870  # rpm
LIDAR_SPEED_PERCENT_56 = 56  # percent  1percent =15 rpm  870 rpm
LIDAR_SPEED_RPM_690_PERCENT = 46  # percent  1percent =15 690rpm
LIDAR_RPM_PER_PERCENT = 15
LIDAR_RPM_690 = 690
LIDAR_RPM_700 = 700

LIDAR_FREQUENCY_PERCENT = 30

NUM_OF_LIDAR_MSGS_TO_TEST = 2
NUM_OF_LIDAR_MSGS_TO_TEST_DOCKSTATION = 2


NUM_OF_LIDAR_SEGMENTS = 12

SEGMENTS_MIN_TO_VAL = {3.142: 0,
                       2.618: 1,
                       2.094: 2,
                       1.571: 3,
                       1.047: 4,
                       0.524: 5,
                       -0.0: 6,
                       -0.524: 7,
                       -1.047: 8,
                       -1.571: 9,
                       -2.094: 10,
                       -2.618: 11}


MAX_NAN_OR_ZEROS_MSGS = 30.0 / NUM_OF_LIDAR_MSGS_TO_TEST * 100  # in percent

WALL_DISTANCE_TEST_NAME = "Distance Calculation Test"
CYLINDER_RECOGNITION_TEST_NAME = "Cylinders Recognition Test"
WALL_NOISE_TEST_NAME = "Wall Noise Test"
STABLE_SEG_PUB_TEST_NAME = "Stable Segments Publish Test"


# NUM_OF_FIRST_MSGS_TO_IGNORE = 10    # for stability
MOVE_FORWARD_SPEED = 0.15    # m/s
TURNING_SPEED = 0.45   # rad/sec

#-------------------------------------------
#HEADCAM CALIBRATION
#-------------------------------------------
HEADCAM_MAX_HEIGHT_TEST_NAME = 'HeadCam Wall Max Min Height Test'

MIN_MAX_NORMALIZATION_VAL = 45.5
TILT_YAW = 0.01
TILT_PITCH = 0.01

CAM_TO_FRONT_DIST = 0.119
LIDAR_TO_CAM_DIST = 0.185 - CAM_TO_FRONT_DIST  # Base to front dist is 18.5 cm
WHEELS_BASELINK = 0.12

#-------------------------------------------
#GROUNDCAM CALIBRATION
#-------------------------------------------
GROUNDCAM_MAX_HEIGHT_TEST_NAME = 'GroundCam Max Min Height Test'
GROUNDCAM_YAW = 0.01
GROUNDCAM_ROLL = 0.01
GROUNDCAM_PITCH = 0.01

GCAM_DIS_CALIBRATION_PARAM = "590"
HCAM_DIS_CALIBRATION_PARAM = "1000"
#auto test
AUTO_TEST_MODE_GCAM_DIS_CALIBRATION = "1"
AUTO_TEST_MODE_GCAM_DIS_TEST = "2"
GROUND_CAL_SUCCUSS_KEY_WORD = "Gcam calibrationResult:success"
GROUND_CAL_FINISHED_KEY_WORD = "calibrationRet:1"

AUTO_TEST_MODE_HCAM_DIS_CALIBRATION = "1"
TEST_RESULT_DEFAULT_ICON_PATH = os.path.join(
    ROOT_DIR, 'resource', 'default.png')
TEST_RESULT_PASS_ICON_PATH = os.path.join(ROOT_DIR, 'resource', 'pass.png')
TEST_RESULT_FAIL_ICON_PATH = os.path.join(ROOT_DIR, 'resource', 'fail.png')
TEST_RESULT_CONNECTED_ICON_PATH = os.path.join(
    ROOT_DIR, 'resource', 'connected.png')
TEST_RESULT_DISCONNECTED_ICON_PATH = os.path.join(
    ROOT_DIR, 'resource', 'disconnected.png')

APP_ANDROID_TOOLS_PATH = os.path.join(
    ROOT_DIR, 'resource', 'android_tools.apk')
DEFAULT_ROBOT_NAME = "Clone"

LUCKY_STAR_TABLET_VER = "lucky_star_tablet_version"
LIDAR_VERSION = "lidar_version"
HEAD_TOF_VERSION = "head_tof_version"
BOTTOM_TOF_VERSION = "bottom_tof_version"
BOTTOM_ST_BOOTLOADER_VERSION = "bottom_st_bootloader_version"
ROBOX_VERSION = "robox_version"
HEAD_VERSION = "head_version"
AUDIO_TILT_VERSION = "audio_tilt_version"
SOM_VERSION = "som_version"
MB_VERSION = "mb_version"
SELF_PHASE_VAL = "self_phase_val"
WIFI_MAC_VAL = "wifi MAC address"
BLUETOOTH_ADDRESS_VAL = "bluetooth address"

TEMI_LAUNCHER_VERSION = "com.roboteam.teamy.usa"
APP_LUCKSTAR_AUTOINSTALL_VER = "com.luckystar.luckstarautoinstall"
APP_CAMERA_VER = "com.roboteam.teamy.camera.usa"
APP_FIND_VER = "com.roboteam.temi.find.usa"
APP_IHEARTRADIO_VER = "com.roboteam.teamy.iheart.usa"
APP_KNOWLEDGE_VER = "com.roboteam.teamy.knowledgeskill.usa"
APP_NEWS_VER = "com.roboteam.teamy.newsskill.usa"
APP_LOCALMEDIA_VER = "com.roboteam.teamy.videodemo.usa"
APP_WEATHER_VER = "com.roboteam.teamy.weatherskill.usa"
APP_YOUTUBE_VER = "com.roboteam.teamy.youtubeskill.usa"
APP_WELCOME_MODE_VER = "com.robotemi.welcomingbtob"
APP_YOUTUBE_VER_NEW = "com.roboteam.teamy.youtubeskill.usa.new"
APP_LAUNCHER_CAPTIVEPORTAL_VER = "com.robotemi.launcher.captiveportal"


TEMI_LAUNCHER_VERSION_CN = "com.roboteam.teamy.china"
APP_LUCKSTAR_AUTOINSTALL_VER_CN = "com.luckystar.luckstarautoinstall"
APP_CAMERA_VER_CN = "com.roboteam.teamy.camera.china"
APP_BTOB_VER_CN = "com.robotemi.btob.china"
APP_AUDIO_VER_CN = "com.robotemi.dingdang.audio.china"
APP_CHAT_VER_CN = "com.robotemi.dingdang.chat.china"
APP_GRAPHIC_VER_CN = "com.robotemi.dingdang.graphic.china"
APP_KNOWLEDGE_VER_CN = "com.robotemi.dingdang.knowledge.china"
APP_MUSIC_VER_CN = "com.robotemi.dingdang.authqqmusic.china"
APP_NEWS_VER_CN = "com.robotemi.dingdang.news.china"
APP_SMARTHOUSE_VER_CN = "com.robotemi.dingdang.smarthouse.china"
APP_WEATHER_VER_CN = "com.robotemi.dingdang.weather.china"
APP_POETRY_VER_CN = "com.robotemi.dingdang.poetry.china"
APP_VEDEO_DEMO_VER_CN = "com.roboteam.teamy.videodemo.china"
APP_FIREDOME_VER_EN = "io.firedome.temi"
APP_BROWER_EN ="com.robotemi.browser"
APP_MESSAGE_PROJETC_VER = "com.ogawa.massageproject"
APP_OGAWA_ROBO_VER = "com.ogawarobo.temi"
APP_PROJECT_TABLTE_TIMI_VER = "com.ogawa.project628all_tablet_temi"
APP_IO_FIREDOME_CN="io.firedome.temi"
APP_TEMI_FACE_EN="com.robotemi.face"
APP_TEMI_FACE_CN="com.robotemi.face"
APP_BROWER_CN ="com.robotemi.browser"
APP_GBOARD_INPUTMETHOD="com.google.android.inputmethod.latin"

IMAGE_VERSION = "image_ver"
BOTTOM_ST_VERSION = "bottom_st_version"

LATEST_ROBOX_DIR_FACTORY = "/mnt/FactoryShare/temi_share/latest_robox/robox_framework/latest"
LATEST_ROBOX_DIR_UDISK_OFFLINE = "/media/ninetripod/ATP/latest_robox/robox_framework/latest"
LATEST_ROBOX_DIR_REPAIR = os.path.join(
    ROOT_DIR, 'resource', 'latest_robox')

FIRMWARE_VERSION_FILE_PATH = os.path.join(
    ROOT_DIR, 'resource', 'firmware_version')
FIRMWARE_VERSION_FILE_PATH_CN = os.path.join(
    ROOT_DIR, 'resource', 'firmware_version_ch')
DEPLOY_FRAMEWORK_FILE_PATH = os.path.join(
    ROOT_DIR, 'scripts', 'deploy_framework.sh')
CHANGE_SCREEN_RESOLUTION_FILE_PATH = os.path.join(
    ROOT_DIR, 'scripts', 'screen_resolution.sh')
FIX_ANDROID_BT_MAC_FILE_PATH = os.path.join(
    ROOT_DIR, 'scripts', 'fix_android_bt_mac.bash')
HARDWARE_CONFIG_PATH = os.path.join(
    ROOT_DIR, 'resource', 'hardware_config')

WIRLESSCHARGE_REPORT = "/Tilt/wirlessCharger_report"
CYL_TURN_SMALL_LEFT_DISTANCE_ERROR_THRESHOLD = 0.18
LIDAR_FREQUENCY_RPM_LOW = 400
DOCK_STATION_ANGLE = CONST_PI_RAD/180 * 200
DOCK_STATION_DISTANCE = 0.65
DOCK_STATION_LENGHTH = 0.17

TOPIC_BUTTON_EVENT = "/Head/button_event"
TOPIC_LED_SOLID_ATP = "/Head/solid_animation_atp"
TOPIC_LED_SOLID = "/Head/solid_animation"

BUTTON_MAIN = "main"
BUTTON_PLUS = "plus"
BUTTON_MINUS = "minus"

COLOR_RED = 1
COLOR_GREEN = 2
COLOR_BLUE = 3

HEAD_TEST_TIME_DURATION = 40
MOTHERBOARD_MEMORY_SIZE = 3900000
HALL_COUNTER_DIFF_THRESH = 20

NUM_OF_LIDAR_MSGS_TO_TEST_ON_LOW_SPEED_RPM = 20
SMT_TEST = "SMT Motherboard test"
LIDAR_FREQUENCY_RPM_HIGH = 900  # rpm
DOCK_STATION_RECOGNITION_700RPM = "dock station recognition with rpm 700"
DOCK_STATION_RECOGNITION_690RPM = "dock station recognition with rpm 690"
DOCK_STATION_RECOGNITION_400RPM = "dock station recognition with rpm 400"
MOTHERBOARD_IMU_DATA_THRESHOLD = 0.1
MOTHERBOARD_IMU_DATA_Z_THRESHOLD = 0.3
LIDAR_FRONT_ANGLE = "lidar_front_angle"
LIDAR_BACK_ANGLE = "lidar_back_angle"
LIDAR_DATA_STABLE_ERRORS_CHECK = "Detection of Lidar datas errors "

TESTING = "testing"

CONNECTION_USER_INFO = "机器人相关固件版本检测以及设备连接检测\n(FWs Version and Connection)"
MB_TEST_USER_INFO = "主板单板功能测试\nMotherboard Test"
HEAD_TEST_USER_INFO = "平板后盖测试\nBack Head Assembly test"
BOX_BACK_HEAD_FUNCTION_USER_INFO = "Box Back head sub-assembly function Auto test\n"
LIDAR_USER_INFO = "雷达校准以及测试\n(Lidar Calibration and Test)"
HEAD_BUTTON_USER_INFO = "头部按钮功能测试\n(Head Push Button Test)"
HEAD_LED_USER_INFO = "头部LED灯功能检测\n(Head LED Test)"
DOCK_STATION_USER_INFO = "雷达充电桩识别测试\n(Home Base Detection Test)"
BOTTOM_RANGE_FINDER_USER_INFO = "底部距离传感器测试\n(Bottom ST Test)"
BACK_TRAY_RANGE_FINDER_USER_INFO = "托盘背部距离传感器测试\n(BackTray ST Test)"
HRGB_BASIC_TEST_USER_INFO = "头部RGB功能测试\n(Head RGB Test)"
TABLET_TEST_USER_INFO = "平板功能测试\n(tablet function test）"
SPEAKERS_TEST_USER_INFO = "扬声器功能测试\n(Speaker Test)"
MICROPHONE_TEST_USER_INFO = "麦克风测试\n(Mic Array Test)"
DOCK_CHARGER_USER_TEST_USER_INFO = "充电桩测试\n(Dock Charger Test)"
GCAM_BASIC_TEST_USER_INFO = "底部摄像头距离测试\n(Ground camera distance calibration)"
GROUNDCAM_SENSOR_NAME_USER_INFO = "底部摄像头TF校准\n(Ground camera TF calibration)"
HCAM_BASIC_TEST_USER_INFO = "头部摄像头距离校准\n(Head TOF camera distance calibration)"
HEADCAM_SENSOR_NAME_USER_INFO = "头部摄像头TF校准\n(Head TOF camera TF calibration)"
MB_IMU_TEST_USER_INFO = "主板陀螺仪功能测试\n(Motherboard IMU Test)"
MB_FAN_TEST_USER_INFO = "主板风扇转速检测\n(Motherboard Fan speed detection)"
ENCODERS_TEST_USER_INFO = "底部轮子编码器功能测试\n(Encoder function Test)"
BALANCE_TEST_USER_INFO = "SIM卡卡托检查\n(SIM Card Ejector Check)"
ATP_WIRELESS_TEST_USER_INFO = "无线充电测试\n(Wireless Charge Test)"
TILT_USER_INFO = "TILT校准以及测试\n(Tilt calibration and Test)"
MB_TABLET_TEST_USER_INFO = "平板功能测试\n(tablet function test)"
MB_CLIFF_TEST_USER_INFO = "悬崖传感器功能测试\n(cliff function test)"
MB_POWER_TEST_USER_INFO = "背部12V电源功能测试\n(12 power function test)"

#SN_GET_INFO_FROM_SERVER = "Try to get Unit Info from Flex server.....\n正在从Flex服务器获取信息...."
SN_GET_INFO_FROM_SERVER = "Try to get Unit Info from longtech server.....\n正在从服务器获取信息...."
STR_SN_GET_READY = "The current robot status: Serial verified, ready to continue!\n机器当前状态:SN序列号验证通过,可以开始测试！"
STR_ROBOT_STATUS = "The current robot Status:\n当前机器人的状态:{}"
STR_ROBOT_BALANCE = "Is the value increasing to 0.5 above suddently\n托盘是否有较大幅度的抖动"
STR_ROBOT_SIM_KAKA_TUO_CHECK = "检查平板后壳SIM卡托是否已经安装"
STR_DOCK_CHARGER_HINT = "Check the dock station if is plugined and restart\n检查是否有插好充电桩，然后重试！"
STR_ENCODER_HINT = "please move TEMI to an empty ground and unplug the HDMI cable.\n请将Tem移动到空地并且拔掉HDMI显示线"
STR_WIRELESS_HINT = "please put the power bank on the back tray\n请将充电宝放在托盘充电位置"
STR_TILT_ANGLE_QUESTION = "Does this look like a {}degrees angle?\n角度看起来是否像{}度"
STR_TILT_FINISHED = "tilt calibration Finished, and click OK!\n(Tilt校准完成，点击OK)"
STR_IMU_HINT = "timeout for the imu test,please retry\n(测试超时，请重新测试)"
STR_IMU_X_SUCCESS = "IMU X: SUCCESS(成功)"
STR_IMU_Y_SUCCESS = "IMU Y: SUCCESS(成功)"
STR_IMU_Z_SUCCESS = "IMU Z: SUCCESS(成功)"
STR_IMU_RAW_DATA_Z_SUCCESS = "IMU RAW DATA Z: SUCCESS(成功)"
STR_IMU_RAW_DATA_VALIDATE_SUCCESS = "IMU RAW DATA VALIDATE: SUCCESS(成功)"
STR_IMU_RAW_DATA_VALIDATE_FAILURE = "IMU RAW DATA VALIDATE : FAILED(失败)"
STR_IMU_RESULT_SUCCESS = "END IMU TEST: SUCCESS(IMU测试成功)"
STR_RGB_MIRRORED = "Is the pic mirrored?\n(RGB图像是否镜像)"
STR_RGB_FLIPPED = "is_rgb_flipped\n(RGB图像是否翻转)"
STR_RGB_CHECK = "is RGB camera good?\n(RGB图像是否良好)"
STR_RGB_WIDE_CHECK = "is RGB wide camera good?\n(请切换到广角镜头RGB预览界面并且检查图像是否良好)"
STR_RGB_NARROW_CHECK = "is RGB wide camera good?\n(请检查平板窄角镜头RGB预览图像是否良好)"
STR_TABLET_FUNCTION_CHECK = "are all the tablet tesets passed?\n(平板测试项是否全都测试通过)"
STR_SPEAKER_UPPER_CHECK = "Did you hear sound from upper speakers?\n(请确认是否听到上部喇叭的声音)"
STR_SPEAKER_LOWER_CHECK = "Did you hear sound from lower speakers?\n(请确认是否听到下部喇叭的声音)"
STR_SPEAKER_NOISE_CHECK = "Did you hear Noise from speakers?\n(请确认是否听到噪音)"
STR_ROBOT_VOLTAGE_POWER = "please put the 12V power test jig  into back connector\n请将测试治具接入背部电源接口"
STR_ROBOT_VOLTAGE_POWER_CONFIRM = "is voltage in the range [11.4,12.6]\n请确认电压范围是否在[11.4,12.6]之间"
# for helpers.get_topic_port
GENERIC_LIB_PATH = os.path.join(
    HOME_FOLDER, "workspace/Robox/ROS/ws/res/generic_lib/")
DEFINES_TOPICS_FILE_PATH = os.path.join(GENERIC_LIB_PATH, "defines_topics.h")
GENERIC_BASE_FILE_PATH = os.path.join(GENERIC_LIB_PATH, "generic_base.h")

# "Tilt/calibrate" should be here?
PUBLISHER_SPECIAL_TOPICS = {"/syscommand": "3000", "Tilt/calibrate": "5232"}
# SPECIAL_NODES = {"/robotNodesStatus": "HM",
#                  "/syscommand": "SYSCOMMAND",
#                  "/Tilt/closed_loop_speed": "TILT_CLOSED_LOOP",
#                  "/command": "COMMAND_MSG",
#                  "/tf": "TF_PORT",
#                  }
SPECIAL_NODES = {
    "/robotNodesStatus": "ZMQ_PORT_HM_START_PORT",
    "/syscommand": "ZMQ_PORT_SYSCOMMAND_START_PORT",
    "/Tilt/closed_loop_speed": "TILT_CLOSED_LOOP",
    "/Head/tof_camera_on_off": "ZMQ_PORT_HEAD_TOF_ON_OFF_DEPTH",
    "/command": "COMMAND_MSG",
    "/tf": "TF",
    "/keepalive": "ZMQ_PORT_HM_KA_START_PORT",
    "/Tilt/set_angle": "TILT_SET_ANGLE"
}
TARGET_LIDAR_RPM_THRESHOLD = 40

# sys commands
SYSCOMMAND_ENABLE_MOTHERBOARD_DEBUG = "set_mb_debug_cmd 1"
SYSCOMMAND_DISABLE_LPM_MODE_COMMAND = "Disable LPM Mode"
SYSCOMMAND_ENABLE_LPM_MODE_COMMAND = "Enable LPM Mode"
SYSCOMMAND_SNOWBOY_TUNING_COMMAND = "snowboy_tuning"
SYSCOMMAND_SNOWBOY_TUNING_SUBCOMMAND = "0.5;0.5;40.0"
GROUND_FORCE_TF_CAL = "GROUND_FORCE_TF_CAL"
GROUND_TF_CALIBRATE_FAILURE = "GROUND_TF_CALIBRATE_FAILURE"
GROUND_TF_CALIBRATE_SUCCUSS = "GROUND_TF_CALIBRATE_SUCCUSS"
ANDROID_TOOLS_PACKAGE_NAME = "com.roboteam.teamy.engineering"
GROUND_CAMERA_FLOOR_CALIBRATION_RESULT = "GROUND_DONE_CALIBRATE"
COMMAND_PARSER_NODE = "command_parser_node"
GROUND_START_CALIBRATE = "GROUND_START_CALIBRATE"
APP_TABLET_APP_PATH = os.path.join(ROOT_DIR, 'resource', 'android_tools.apk')
APP_TABLET_RESULT_PATH = os.path.join(
    ROOT_DIR, 'resource', 'android_tablet_test.txt')
TABLET_RESULT_SCAN_PATH = "/sdcard/android_tablet_test.txt"
TABLET_5G_MODULE_PATH = os.path.join(
    ROOT_DIR, 'resource', '5G_module.txt')
ROBOT_MANAGER_NODE = "robot_manager_node"
TILT_EQUALIZER_TOPIC = "/Tilt/equalizer_atp"
ENCODER_CALIBRATE_TOPIC = "/Motherboard/calibrate_mag_sensors_atp"
GROUND_CAMERA_VERSION_FILE_PATH = "/home/{}/ground_version".format(USERNAME)
HEAD_TOF_CAMERA_VERSION_FILE_PATH = "/home/{}/head_version".format(USERNAME)
GROUND_CAM_SELF_PHASE_FILE_PATH = "/home/{}/robot_config/self_phase_val".format(
    USERNAME)
GROUND_CAM_PUB_NODE_LOG_PATH = "/home/{}/logs/ground_camera_pub/".format(
    USERNAME)
GROUND_CAM_FLOOR_CALIBRATION_FAIL_RESULT = ""
GROUND_SEND_CAL_VAL = "GROUND_SEND_CAL_VAL"
GROUND_GET_CAL_VAL = "GROUND_GET_CAL_VAL"
MODULE_FILE_PATH = "/home/{}/robot_config/model.txt".format(USERNAME)
MODULE_NAME_DVT5 = "DVT5"
MODULE_NAME_V3 = "v3"
KEY_WORD_FOR_V3_TABLET = "rk3399"
KEY_WORD_FOR_LUCKSTAR_TABLET = "rk3288"
MODULE_NAME_KEY = "model_name"
TABLET_MODEL = "TABLET_MODEL"
ANDROID_TOOLS_APK_VERSION = "10"
GROUND_CAMERA_TF_CALIBRATION_FAIL = "Ground camera calibration failed, please input calibration order again."
GROUND_CAMERA_IS_BAD = "GROUND_CAMERA_IS_BAD"

GROUND_CAMERA_LATEST_FW_PATH = os.path.join(
    LATEST_FIRMWARE_DIR, "53956e234e00bbc9719da83adec7e257_2.5.4.ifw")
BOTTOM_ST_APP_LATEST_FW_PATH = os.path.join(
    LATEST_FIRMWARE_DIR, "TOF_2d_32f401_APP.bin")
BOTTOM_ST_BOOT_LOADER_LATEST_FW_PATH = os.path.join(
    LATEST_FIRMWARE_DIR, "TOF_2d_32f401_bootloader_new.bin")

# station name
HEAD_TEST_STATION = "HEADCARD_PART"
MB_TEST_STATION = "Mother"
ATP_STATION = "ATP"
SOFTWARE_UPGRADE = "Software Upgrade"
ATP_GO_STATION = "ATP GO"
FG_STATION = "FG"
BURN_IN_STATION = "BURN_IN"
TILT_PART_STATION = "TILT_PART"

TABLET_VERSION_ACCEPTABLE_LST = ["20190419", "20190627"]
ENG_VERSION_NAME = "usa"
CH_VERSION_NAME = "china"

HRGB_FPS_VALUE_THRESHOLD_20 = 20
HRGB_FPS_VALUE_THRESHOLD_15 = 15
SUNNY_HRGB_SUPPORT_YUV_RESOLUTION_LST = ["400x300", "416x312", "2592x1944", "2048x1536",
                                         "1920x1080", "1600x1200", "1280x960", "1280x720", "1024x768", "800x600", "640x480"]
MTD_HRGB_SUPPORT_YUV_RESOLUTION_LST = ["1280x720", "720x480"]


MB_TEST_NAME_IMU = "mb imu test"
MB_TEST_NAME_ENCODER = "mb encoder test"
MB_TEST_NAME_BOTTROM_ST = "bottom st test"
MB_TEST_NAME_LIDAR = "lidar test"
MB_TEST_NAME_GCAM = "gcam test"
MB_TEST_NAME_HCAM_RGB = "hcam rgb test"
MB_DDR_TEST = "Motherboard DDR test"
MB_TEST_NAME_TILT = "tilt test"
MB_TEST_NAME_FAN = "fan test"
MB_TEST_NAME_CLIFF = "cliff sensor test"
MB_TEST_NAME_HEAD_ORBBEC_CAMERA = "head orbbec camera test"
MB_TEST_NAME_GROUND_ORBBEC_CAMERA = "ground orbbec camera test"
HEAD_CARD_USB_BOARD_U_DISK_TEST = "head card usb board u disk test"

MB_TEST_ITEMS = [
    MB_TEST_NAME_IMU,
    MB_TEST_NAME_ENCODER,
    MB_TEST_NAME_BOTTROM_ST,
    MB_TEST_NAME_LIDAR,
    MB_TEST_NAME_GCAM,
    MB_TEST_NAME_HEAD_ORBBEC_CAMERA,
    MB_TEST_NAME_TILT,
    MB_TEST_NAME_FAN,
    MB_DDR_TEST
]

UPDATE_TF_VALUE_COMMAND = "update_tf_value"
ADB_TRANSFER_TEST_TMP_DIR = "/tmp"  # os.path.join(ROOT_DIR, 'resource')
TABLET_DES_PATH = "/sdcard/"
ADB_TRANSFER_SPEED_THRESHOLD = 1000000  # 1M/s
HEAD_TOF_NOISE_GOOD = "Hcam is good!"
HEAD_TOF_DIS_CALIBRATION_GOOD = "Hcam calibrationResult:success"
AUTO_TEST = False
MIN_TOLERACE_CHECK_SUM_ERRORS = 1

MICROPHONE_RIGHT_BACK = "MICROPHONE_RIGHT_BACK"
MICROPHONE_LEFT_BACK = "MICROPHONE_LEFT_BACK"
MICROPHONE_LEFT_FRONT = "MICROPHONE_LEFT_FRONT"
MICROPHONE_RIGHT_FRONT = "MICROPHONE_RIGHT_FRONT"

MIC_TEST_MODE_DINGDANG = False
UPDATE_BOTTOM_ST_SCRIPT_PATH = os.path.join(
    ROOT_DIR, 'scripts/upgrade_bottom_tof_from_1_1.bash')
UPDATE_GROUND_CAMERA_FW_SCRIPT_PATH = os.path.join(
    ROOT_DIR, 'scripts/groundcam_fws_2_5_6_upgrade.bash')
UPDATE_GROUND_ORBBEC_CAMERA_FW_SCRIPT_PATH = os.path.join(
    ROOT_DIR, 'scripts/upgrade_orbbec_camera_2435.bash')
EN_JSON_VERSION_PATH = os.path.join(ROOT_DIR, 'resource', 'versions_en.json')
CH_JSON_VERSION_PATH = os.path.join(ROOT_DIR, 'resource', 'versions_ch.json')
TABLET_VERSION_JSON_LOCATION = "storage/emulated/0/"

LATEST_APP_EN_DIR = os.path.join(LATEST_FIRMWARE_DIR, "en_app")
LATEST_APP_CN_DIR = os.path.join(LATEST_FIRMWARE_DIR, "cn_app")

TEAD_TOF_NOISE_CHECK = "check_noise"
HEAD_TOF_NOISE_RESULT = "HEAD_TOF_NOISE_RESULT"
BAD_TOF = "BAD_TOF"
GOOD_TOF = "GOOD_TOF"
MIC_GAIN = 20

CAL_CLIFF_SUCCEED_CMD = "cal cliff succeed"
CAL_CLIFF_FAILED_CMD = "cal cliff failed"
CLIFF_GET_VALUE_CMD = "cliff_get_value"
CLIFF_SEND_CMD = "cliff_send_value"
NEW_MB_VERSION = "1"
OLD_MB_VERSION = "0"
NUM_MB_TEST_ITEMS = 8
SYSCOMMAND_CAL_CLIFF_SENSOR_COMMAND = "cal cliff start"

OLD_MB_DDR3_FREQUENCY = "666000000"
NEW_MB_DDR4_FREQUENCY = "856000000"

LIDAR_TYPE_YDLIDAR = "ydlidar"
LIDAR_TYPE_BLUESEA_50C = "bluesea50c"
LIDAR_SPEED_BLUESEA_RPM = 600
LIDAR_SPEED_YD_RPM = 700

HEAD_ORBBEC_TOF_CAMERA_TYPE = "head_orbbec_tof"
GROUND_ORBBEC_TOF_CAMERA_TYPE = "ground_orbbec_tof"

HEAD_INMOTION_TOF_CAMERA_TYPE = "head_inmotion_tof"
GROUND_INMOTION_TOF_CAMERA_TYPE = "ground_inmotion_tof"

HEAD_ORBBEC_TOF_NEW_CAMERA_TYPE = "new_head_orbbec_tof"
GROUND_ORBBEC_TOF_NEW_CAMERA_TYPE = "new_ground_orbbec_tof"

HEAD_ORBBEC_RGB_CAMERA_TYPE = 4
GROUND_ORBBEC_RGB_CAMERA_TYPE = 5

HEAD_OTHERS_RGB_CAMERA_TYPE = 6
LIDAR_TYPE_FILE_PATH = "/home/{}/robot_config/lidar_type.txt".format(USERNAME)

ORBBEC_TOF_CAMERA_VENDOR = "2bc5:060e"
ORBBEC_RGB_CAMERA_VENDOR = "2bc5:050e"

ORBBEC_TOF_NEW_CAMERA_VENDOR = "2bc5:0657"
ORBBEC_RGB_NEW_CAMERA_VENDOR = "2bc5:0577"


GROUND_CAMERA_BUS_NO_INFO = "Bus 005"
HEAD_CAMERA_BUS_NO_INFO = "Bus 001"
HEAD_TF_CAL = "HEAD_TF_CAL"
HEAD_TF_CALIBRATE_SUCCUSS = "HEAD_TF_CALIBRATE_SUCCUSS"
HEAD_TF_CALIBRATE_FAILURE = "HEAD_TF_CALIBRATE_FAILURE"
HEAD_CAM_GET_VERSION = "HEAD_CAM_GET_VERSION"
DEPTH_GET_STREAM = "DEPTH_GET_STREAM"
NEW_DEPTH_GET_STREAM = "Camera depth FPS"
RGB_AVG_FPS = "RGB_AVG_FPS"
NEW_RGB_AVG_FPS = "Camera rgb FPS"

LIDAR_MODULE = "LIDAR_MODULE"
ANDROID_TABLET_MODULE = "ANDROID_TABLET_MODULE"
GROUND_CAM_MODULE = "GROUND_CAM_MODULE"
HEAD_CAM_MODULE = "HEAD_CAM_MODULE"
CLIFF_SENSOR_MODULE = "CLIFF_SENSOR_MODULE"
BACK_TRAY_CHARGE_MODULE = "BACK_TRAY_CHARGE_MODULE"
HEAD_METHOD_SUNNY_RGB_CAM_MODULE = "HEAD_METHOD_SUNNY_RGB_CAM_MODULE"
HEAD_CARD_RGB_TEST_MODULE="HEAD_CARD_RGB_TEST_MODULE"
SPECIAL_TOPICS = {
    "/syscommand": "11300",
    "/command": "11600",
    "/Tilt/set_angle": "11612",
    "/Tilt/closed_loop_speed": "11607",
    "/Tilt/equalizer": "11620"
}

