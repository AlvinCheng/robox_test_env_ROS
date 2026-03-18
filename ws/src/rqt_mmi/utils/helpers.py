import csv
import datetime
import itertools
import json
import logging
import math
import os
import os.path
import pickle
import re
import shutil
import subprocess
import sys
import threading
import time
from StringIO import StringIO
from time import sleep

import numpy as np
import pandas
import roslaunch
import rosnode
import sensor_msgs.point_cloud2 as pc2
import tf
from geometry_msgs.msg import Twist
from tf import transformations
import subprocess
import httplib
import config
# ------------------------------------------------------------------------------------------------------
# STATIC HELPER FUNCTIONS
# ------------------------------------------------------------------------------------------------------

def singleton(cls, *args, **kw):  
    instances = {}  
    def _singleton():  
        if cls not in instances:  
            instances[cls] = cls(*args, **kw)  
        return instances[cls]  
    return _singleton

def run_script_with_sudo(script):
    command = "echo %s |sudo -S sh %s" % (config.SUDO_PASSWORD, script)
    print command
    process = subprocess.Popen(['xterm', '-e', command], stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                            stdin=subprocess.PIPE)
    return process

def run_script(script):
    command = "bash %s" % script
    process = subprocess.Popen(['xterm', '-e', command], stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                            stdin=subprocess.PIPE)
    return process

def getLatestLogFile():
    base_dir = config.LOGS_TILT_NODE_DIR
    l = os.listdir(base_dir)
    l.sort(key=lambda fn: os.path.getmtime(base_dir + fn) if not os.path.isdir(base_dir + fn) else 0)
    d = datetime.datetime.fromtimestamp(os.path.getmtime(base_dir + l[-1]))
    print('the latest file:{}'.format(l[-1]))
    return l[-1]


def get_robot_name():
    filePath = config.ROBOT_NAME_FILE_PATH
    if not os.path.exists(filePath):
        return None
    file_ob = open(filePath, 'r+')

    robot_name = file_ob.read()
    robot_name = robot_name.strip('\n')

    return robot_name


def get_test_program_version():
    filePath = config.PROGRAM_VERSION_PATH
    if not os.path.exists(filePath):
        return None
    file_ob = open(filePath, 'r+')

    version = file_ob.read()
    version = version.strip('\n')

    return version


def start_log_session(filename, log_name):
    logFormatter = logging.Formatter("%(message)s")

    logger = logging.getLogger(log_name)
    # logger.basicConfig(filename=filename,level=logging.DEBUG,
    #                     format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    #                     datefmt='%m/%d/%Y %I:%M:%S %p')
    # create console handler and set level to debug
    logger.setLevel(logging.DEBUG)

    file_handler = logging.FileHandler(filename)
    file_handler.setFormatter(logFormatter)

    # stream_handler = logging.StreamHandler(sys.stdout)
    # # ch.setLevel(logging.DEBUG)
    # stream_handler.setFormatter(logFormatter)
    # create formatter
    # formatter = logging.Formatter('%(message)s')

    # add formatter to ch

    # add ch to logger
    logger.addHandler(file_handler)
    # logger.addHandler(stream_handler)

    return logger


#
# def start_log_session(filename,log_name):
#
#     logging.basicConfig(level=logging.DEBUG,
#                         format='%(asctime)s %(name)-12s %(levelname)-8s %(message)s',
#                         datefmt='%m-%d %H:%M',
#                         filename=filename,
#                         filemode='w')
#     # define a Handler which writes INFO messages or higher to the sys.stderr
#     console = logging.StreamHandler()
#     console.setLevel(logging.INFO)
#     # set a format which is simpler for console use
#     formatter = logging.Formatter('%(name)-12s: %(levelname)-8s %(message)s')
#     # tell the handler to use this format
#     console.setFormatter(formatter)
#     # add the handler to the root logger
#     logging.getLogger('').addHandler(console)
#
#     # Now, we can log to the root logger, or any other logger. First the root...
#
#     # Now, define a couple of other loggers which might represent areas in your
#     # application:
#
#     logger1 = logging.getLogger(log_name)
#
#     return logging
#     # logger2 = logging.getLogger('myapp.area2')


def start_log_session_with_class(fileName):
    logFormatter = logging.Formatter("%(asctime)s [%(levelname)-5.5s]  %(message)s")

    rootLogger = logging.getLogger("my_log")

    fileHandler = logging.FileHandler(fileName)
    fileHandler.setLevel(logging.DEBUG)
    fileHandler.setFormatter(logFormatter)
    rootLogger.addHandler(fileHandler)

    consoleHandler = logging.StreamHandler(sys.stdout)
    consoleHandler.setLevel(logging.DEBUG)
    consoleHandler.setFormatter(logFormatter)
    rootLogger.addHandler(consoleHandler)

    # stdout_logger = logging.getLogger('STDOUT')
    # sl = StreamToLogger(stdout_logger, logging.INFO)
    # sys.stdout = sl
    #
    # stderr_logger = logging.getLogger('STDERR')
    # sl = StreamToLogger(stderr_logger, logging.ERROR)
    # sys.stderr = sl
    #
    # debug_logger = logging.getLogger('DEBUG')
    # debug_sl = StreamToLogger(debug_logger, logging.INFO)
    # sys.stderr = sl

    return rootLogger


def exception_routine(ex):
    print_dashed_line()
    print "\n\n***ERROR!***\n"
    print "\n Error Message :  {} ".format(ex.message)
    lines = []
    lines.append(sys.exc_info()[-1].tb_lineno)
    next_line = sys.exc_info()[-1].tb_next
    while next_line != None:
        lines.append(next_line.tb_lineno)
        next_line = next_line.tb_next
    print "\n"

    print('Error on line {}'.format(lines), type(ex))
    print_dashed_line()


def ask_user_a_question(question_str):
    max_retries = 3
    counter = 0

    # print "\n" + "-" * 50
    print_dashed_line()

    while counter < max_retries:

        ans = raw_input("{}  \n\nOK ??\n\n[ Y / N ]\n".format(question_str))

        print_dashed_line()

        if ans.lower() in config.YES_LIST:
            return True

        elif ans.lower() in config.QUIT_LIST:
            return False

        else:
            print "\nWrong Input! Try Again:\n\n"
            counter += 1

    print "Max retries exceeded!! Cancelling..."
    print_dashed_line()

    return False


def ask_user_to_do_something(instructions_str):
    max_retries = 3
    counter = 0

    while counter < max_retries:

        msg = "Press 'Enter' if finished succesfully, or type 'Exit' to quit."

        print_dashed_line()

        if instructions_str:
            ans = raw_input("{}\n\n{}\n".format(instructions_str, msg))
        else:
            ans = raw_input("{}".format(msg))

        print_dashed_line()

        if ans.lower() == "":
            return True

        elif ans.lower() in config.YES_LIST:
            return True

        elif ans.lower() in config.QUIT_LIST:
            return False

        else:

            print "\n\nWrong Input! Try Again:\n\n"
            counter += 1

    print "Max retries exceeded!! Cancelling..."
    return False


def print_dashed_line():
    print "\n" + "-" * config.NUM_OF_DASHES + "\n"


def print_asterix_line():
    print "\n" + "*" * config.NUM_OF_DASHES + "\n"


# def shutdown_program():
#
#     kill_all_rosnodes()
#     sys.exit(1)

def copy_file(src, dst):
    if not os.path.isfile(src):
        err_msg = "File '{}' Not Found!".format(dst)
        raise IOError(err_msg)

    shutil.copy(src, dst)


def print_file_creation_modification_date(filePath):
    print("\nLast Modified : {}\n".format(time.ctime(os.path.getmtime(filePath))))
    print("\nCreated At    : {}".format(time.ctime(os.path.getctime(filePath))))


def get_curr_time_str():
    now_time = time.strftime("%d-%b-%H:%M", time.localtime())
    return now_time


def stamp2str(stamp):
    sec = str(stamp.secs)
    nsec = str(stamp.nsecs)
    while len(nsec) < 9:
        nsec = '0' + nsec
    # return sec + "." + nsec
    return sec + "." + nsec[0]


def get_all_possibilities_from_multiple_lists(lst_of_lsts):
    return sorted(list(itertools.product(*lst_of_lsts)))


def frange(start, stop, step=1.0):
    ''' "range()" like function which accept float type'''
    lst = []
    i = start
    while i <= stop:  # including last item
        lst.append(round(i, 2))
        i += step

    return lst


def read_string_from_file(file_path):
    rqt_conf_file = open(file_path, 'r+')
    if not os.path.exists(file_path):
        return None
    rqt_param_str = rqt_conf_file.read()
    rqt_param_str = rqt_param_str.strip('\n')
    rqt_conf_file.close()

    return rqt_param_str


def strip_path_from_name(path):
    name = path
    if "/" in path:  # in case given path
        name = path[path.rfind("/") + 1:]

    return name


def multiThreading_routine(func_name, relevant_list):
    threads = []

    for i in range(len(relevant_list)):
        try:
            t = threading.Thread(target=func_name, args=(relevant_list[i],))
            t.start()
            threads.append(t)
            # t.join()

        except Exception as ex:
            print ex
            # RUNTIME_ERRORS.append(ex.message)

    # wait for all threads before continuing

    for t in threads:
        t.join()


def convert_quaternion_to_euler(pose):
    quaternion = (
        pose.orientation.x,
        pose.orientation.y,
        pose.orientation.z,
        pose.orientation.w)
    euler = transformations.euler_from_quaternion(quaternion)
    roll = euler[0]
    pitch = euler[1]
    yaw = euler[2]
    return (roll, pitch, yaw)


def convert_from_wheels_to_base_link_frame(tf):
    t = tf.getLatestCommonTime(config.BASE_LINK_FRAME, config.WHEELS_FRAME)
    position, quaternion = tf.lookupTransform(config.BASE_LINK_FRAME, config.WHEELS_FRAME, t)
    return position, quaternion


def get_r_teta_from_wheel_to_base_link(r, theta):
    dist = config.WHEELS_BASELINK + r * math.cos(theta)
    y = r * math.sin(theta)

    new_r = math.sqrt(math.pow(y, 2) + math.pow(dist, 2))
    new_theta = math.atan(y / dist)
    return new_r, new_theta


def convert_from_camFrame_to_baseLinkFrame(trans, rot, x_pos, y_pos, z_pos):
    mat44 = np.dot(tf.transformations.translation_matrix(trans),
                   tf.transformations.quaternion_matrix(rot))
    xyz = tuple(np.dot(mat44, np.array([x_pos, y_pos, z_pos, 1.0])))[:3]
    print "convert_from_camFrame_to_baseLinkFrame rot:{}".format(rot)
    return xyz


def calc_dist_between_2_points(a, b):
    dist = np.linalg.norm(np.array(a) - np.array(b))
    return round(dist, 2)


def calc_eaucleadean_distance(dx, dy):
    r = math.sqrt(math.pow(dx, 2) + math.pow(dy, 2))
    return r


def calc_average(num, sum):
    if sum == 0:
        return 0
    else:
        return round((float(num) / float(sum) * 100), 2)


def get_histogram_of_lst(lst, bins):
    if len(lst) == 0:
        return

    counts, bins = np.histogram(lst, bins=bins)
    percentage_lst = [int(x / float(len(lst)) * 100) for x in counts]
    return percentage_lst


def convert_seconds_to_time_str(secs):
    time_str = time.strftime("%H:%M:%S", time.gmtime(secs))
    return time_str


def print_table(lst_of_lsts, rows_lst, columns_lst):
    data = np.array(lst_of_lsts)
    print pandas.DataFrame(data, rows_lst, columns_lst)


def calc_r_teta_from_point_in_space(robot_x, robot_y, object_x, object_y):
    dx = object_x - robot_x
    dy = object_y - robot_y
    r = calc_eaucleadean_distance(dx, dy)

    if r == 0:
        return (0.0, 0.0)

    if dy == 0.0:
        dy = 1

    if dx == 0.0:
        dx = 0.0001

    num = dy / dx

    teta = math.atan(num)

    return (r, teta)


def calc_avg_list_of_many_lsts(lst_of_lsts):
    data = np.array(lst_of_lsts)
    avg_lst = np.mean(data, axis=1)
    return avg_lst.tolist()


def calc_degrees_between_two_objects(obj1, obj2):
    return math.degrees(abs(obj1.angle - obj2.angle))



#
# not working yet
# def set_multiple_rosparam_parameters(dic_of_params):
#
#     dic_str = str(dic_of_params)
#
#     # rospy.set_param('gains',dic_str)
#     rospy.set_param('gains',dic_of_params)
#     # os.system("rosparam set {} {}".format(param_name,val))

def read_and_parse_file(fileName, parse_str):
    file_ob = open(fileName, 'r')
    data = file_ob.read().strip("\n")
    lst_of_items = data.split(parse_str)
    return lst_of_items


def read_csv_to_dic(fileName, sort_by):
    # reads any csv file and save dic where the key is the sort by parameter
    reader = csv.DictReader(open(fileName, 'r'))
    result = {}
    for row in reader:
        if sort_by not in row.keys():
            raise KeyError("Title Name is not found in CSV file")
        title = row[sort_by]
        result[title] = {}
        for column, value in row.items():
            if value == "":
                raise KeyError("Some values in the '{}' file are empty.\n"
                               "  Fix file and try again.".format(config.OBJECTS_CSV_FILE_PATH))
            elif column == sort_by:  # usualy string
                result[title][column] = value
            else:
                result[title][column] = float(value)

    return result


def write_dic_to_csv(my_dic, fileName):
    with open(fileName, 'w') as csvfile:
        fieldnames = my_dic.values()[0].keys()
        writer = csv.DictWriter(csvfile, fieldnames=fieldnames)

        writer.writeheader()
        for key_name, vals in my_dic.items():
            writer.writerow(vals)

    print "\nSaved new CSV file at '{}'".format(fileName)


# ------------------------------------------------------------------------------------------------------
# INIT HELPER FUNCTIONS
# ------------------------------------------------------------------------------------------------------
def get_output_file_name(bag_stage_name, output_type='', item_type=''):
    file_name = bag_stage_name + "[%s]%s" % (output_type, item_type)

    return file_name


def read_pointCloud(pc_msg, field_names_tup, skip_nans_bool=True):
    pc_lst = pc2.read_points(pc_msg, field_names=field_names_tup, skip_nans=skip_nans_bool)

    return pc_lst


def generate_pickle_output_file(bag_file_obj, output_type, item_to_unpack):
    # file_name = get_output_file_name(bag_file_obj.stage_name,output_type,"[pickle]")

    file_name = bag_file_obj.pickleName
    file_path = bag_file_obj.picklePath
    if bag_file_obj.rqtConfig != '':
        file_path = bag_file_obj.rqtPicklePath

    output_file = open(file_path + file_name, "w+")
    pickle.dump(item_to_unpack, output_file)
    output_file.close()


def write_json_obj_to_file(obj, fileName):
    file_ob = open(fileName, "w+")
    json.dumps(obj, file_ob, ensure_ascii=False, indent=4, sort_keys=True)
    file_ob.close()


def open_roscore_terminal(TERMINALS):
    print "\nStarting Roscore..."

    terminal = ['gnome-terminal']
    terminal.extend(['-x', 'sh', '-c', 'cd %s ; %s' % (config.ROS_FOLDER, "roscore")])
    process = subprocess.Popen(terminal, stdout=subprocess.PIPE, stderr=subprocess.PIPE, stdin=subprocess.PIPE)
    TERMINALS.append(process)

    time.sleep(2)


def open_new_terminal(path, command, TERMINALS):
    # terminal = ['gnome-terminal']
    # terminal.extend(['-x', 'sh', '-c', 'cd %s ; %s' %(path,command)])
    terminal = ['xterm', '-e', 'cd {}; {}'.format(path, command)]
    print "terminal command:{}".format(terminal)
    process = subprocess.Popen(terminal, stdout=subprocess.PIPE, stderr=subprocess.PIPE, stdin=subprocess.PIPE)
    sleep(3)
    TERMINALS.append(process)
    return process


# def open_new_terminal_with_sudo(command):
#
#     # terminal = ['gnome-terminal']
#     # terminal.extend(['-x', 'sh', '-c', 'sudo -S %s ; 1\n' %(command)])
#     # process = subprocess.Popen(terminal, stdout=subprocess.PIPE, stderr=subprocess.PIPE, stdin=subprocess.PIPE)
#     passw = config.SUDO_PASSWORD + "\n"
#     os.popen("sudo -S %s" % (command)).write(passw)
#     # process.communicate('1\n')

def activate_ros_launch(path_to_launch_file, launch_file_name, TERMINALS):
    print "\nStarting ROS Nodes..."
    open_new_terminal(path_to_launch_file, "roslaunch " + launch_file_name, TERMINALS)
    # uuid = roslaunch.rlutil.get_or_generate_uuid(None, False)
    # roslaunch.configure_logging(uuid)
    # launch = roslaunch.parent.ROSLaunchParent(uuid, [path_to_launch_file + launch_file_name])
    #
    # launch.start()
    # TERMINALS.append(launch)

    sleep(2)


# def activate_ros_launch(TERMINALS):
#
#     package = config.ROS_LAUNCH_CALIBRATE_ODOM_PATH
#     executable = config.ROS_LAUNCH_CALIBRATE_ODOM_NAME
#
#     node = roslaunch.core.Node(package, executable)
#
#     launch = roslaunch.scriptapi.ROSLaunch()
#     launch.start()
#
#     process = launch.launch(node)
#     print process.is_alive()
#     # process.stop()
#
#     TERMINALS.append(node)


def kill_rosbag_terminal(TERMINALS):
    os.system("rosnode kill {}".format(TERMINALS[-1]))
    sleep(1)


def kill_node(node_name):
    os.system("rosnode kill /{}_node".format(node_name))
    sleep(0.5)


def kill_roscore():
    # os.system("killall -9 roscore")
    os.system("killall -9 rosmaster")


def kill_terminals(TERMINALS):
    print "\nKilling ROS Nodes...\n"

    kill_all_rosnodes()
    sleep(3)
    kill_roscore()

    sleep(1)

    # for terminal in TERMINALS:
    #     terminal.terminate()
    #     terminal.kill()


def get_node_pid(node_name):
    try:
        pid = subprocess.check_output(["pidof", node_name + "_node"])
        return int(pid.strip('\n'))
    except Exception as ex:
        raise Exception(ex.message)


def get_ros_nodes_names():
    lst_of_nodes = rosnode.get_node_names()
    return lst_of_nodes


def kill_all_rosnodes():
    lst_of_nodes = get_ros_nodes_names()

    rosnode.kill_nodes(lst_of_nodes)
    sleep(3)


def kill_specific_node(nodeName, lst_of_nodes):
    for node in lst_of_nodes:
        if nodeName in lst_of_nodes:
            rosnode.kill_nodes(node)


def check_if_node_is_running(node_name):
    rosNodes = [node[1:-5] for node in get_ros_nodes_names()]
    if node_name in rosNodes:
        ans = True
    else:
        ans = False

    return ans


def run_rviz_in_background(terminals):
    open_new_terminal(config.ROS_FOLDER, "rviz rviz", terminals)


def get_answer_from_cmd(command):
    output = subprocess.Popen(command, stdout=subprocess.PIPE, stderr=subprocess.PIPE, shell=True).communicate()[0]
    return output


def start_node_in_new_terminal(node_name, terminals):
    command = 'source /home/ninetripod/workspace/Robox/ROS/ws/devel/setup.bash;rosrun {} {}_node;'.format(node_name, node_name)

    process = open_new_terminal(config.ROS_WS_FOLDER, command, terminals)

    print "\nStarting ROS Node : '{}'".format(node_name)
    return process

def start_node_in_new_terminal_with_taskset(node_name, terminals):
    command = 'source /home/ninetripod/workspace/Robox/ROS/ws/devel/setup.bash;rosrun {} {}_node;'.format(node_name, node_name)

    process = open_new_terminal(config.ROS_WS_FOLDER, command, terminals)

    print "\nStarting ROS Node : '{}'".format(node_name)
    return process


def send_movement_x_axis_command_to_robot(publisher, x_dixtance):
    runTime = x_dixtance / config.MOVE_FORWARD_SPEED
    move_msg = Twist()
    stop_msg = Twist()

    move_msg.linear.x = config.MOVE_FORWARD_SPEED

    publisher.publish(move_msg)
    time.sleep(runTime)
    publisher.publish(stop_msg)


def send_movement_yaw_axis_command_to_robot(publisher, yaw):
    runTime = config.CONST_2_PI_RAD / yaw

    move_msg = Twist()
    stop_msg = Twist()

    move_msg.angular.z = config.TURNING_SPEED

    publisher.publish(move_msg)
    time.sleep(runTime)
    publisher.publish(stop_msg)


# ------------------------------------------------------------------------------------------------------
# RQT_RECONFIGURE
# ------------------------------------------------------------------------------------------------------
def set_dynamic_reconfigure_parameter(node_name, param_name, val):
    # dynamic_reconfigure.client.
    rqt_command = "rosrun dynamic_reconfigure dynparam set {}_node {} {}".format(node_name,
                                                                                 param_name,
                                                                                 val)
    os.system(rqt_command)

    print "\nSetting dynamic reconfigure parameter:\n" \
          "  - {} : '{}'\n".format(param_name, val)




def read_text_dictionary_file_into_dic(file_path):
    """
    text file should be
    param= value

    :param filepath:
    :return:
    """
    if not os.path.isfile(file_path):
        # return None
        raise Exception("File '{}' Not Found !".format(file_path))

    try:
        file_ob = open(file_path, 'r')
        lines = file_ob.readlines()
        param_dic = {}

        for line in lines:
            line = line.strip(" ;,\n")
            if line == "":
                continue
            item = line.split("=")
            if len(item) != 2:
                raise Exception("Invalid arguments in config {}".format(line))
            param = item[0]
            val = float(item[1].strip('f'))
            param_dic[param] = val

        file_ob.close()

        return param_dic

    except Exception as ex:
        raise ex

    return None


def read_text_dictionary_file_into_dic2(file_path):
    if not os.path.isfile(file_path):
        # return None
        raise Exception("File '{}' Not Found !".format(file_path))

    try:
        file_ob = open(file_path, 'r')
        lines = file_ob.readlines()
        param_dic = {}

        for line in lines:
            line = line.strip(" ;,\n")
            if line == "":
                continue
            item = line.split("=")
            if len(item) != 2:
                raise Exception("Invalid arguments in config {}".format(line))
            param = item[0]
            val = item[1]
            param_dic[param] = val

        file_ob.close()

        return param_dic

    except Exception as ex:
        raise ex

    return None


def write_dictionary_to_text_file(filePath, data_dic):
    try:
        file_ob = open(filePath, 'w+')
        for key in sorted(data_dic.keys()):
            val_str = "{}f".format(data_dic[key])
            file_ob.write("{}={};\n".format(key, val_str))

        file_ob.close()

    except Exception as ex:
        raise Exception("Error Writing To Text file File : {}".format(filePath))


# ---------------------------------------------------------------------------------------------------------------
# CONVERSIONS
# ---------------------------------------------------------------------------------------------------------------


def rad_2_deg(rad):
    deg = math.degrees(rad) + 180
    return deg


def deg_2_rad(deg):
    rad = math.radians(deg) - math.pi
    return rad


def yaw_normalization(yaw):
    new_yaw = 0

    if yaw < 0:
        new_yaw = yaw * -1
    elif yaw > 0:
        new_yaw = config.CONST_2_PI_RAD - yaw

    return new_yaw


"""
the lidar publishes results with a 1.87 offset angle,meaning the
first range is actualy the 1.87 rad angle range
"""


def normalize_angle(angle):
    # new_angle = config.CONST_2_PI_RAD - (angle + config.ANGLE_OFFSET)
    # new_angle = angle + config.ANGLE_OFFSET

    if angle >= config.CONST_2_PI_RAD:
        angle -= config.CONST_2_PI_RAD
    if angle < 0:
        angle += config.CONST_2_PI_RAD

    return angle


def angle2idx(scam_msg, desired_angle):
    desired_idx = int(desired_angle / scam_msg.angle_increment)
    return desired_idx


# ---------------------------------------------------------------------------------------------------------------
# Calibration Helpers
# ---------------------------------------------------------------------------------------------------------------
def fix_scam_ranges_lst(ranges, angle_increment):
    idx_offset = int(config.ANGLE_OFFSET / angle_increment)
    new_ranges = ranges[idx_offset:] + ranges[:idx_offset]
    rev_ranges = new_ranges[::-1]  # need to reverse because they are saved backwards
    return rev_ranges


# def fix_scam_msg_like_tf(msg):

#     idx_offset = int(config.ANGLE_OFFSET / msg.angle_increment)
#     new_ranges =  msg.ranges[idx_offset:] + msg.ranges[:idx_offset]
#     rev_ranges = new_ranges[::-1] #need to reverse because they are saved backwards
#     msg.ranges = rev_ranges
#     return msg

def load_tf_params(tf_dic):
    config.ANGLE_OFFSET = - tf_dic[config.TF_CONFIG_ANGLE_OFFSET]
    config.TILT_PITCH = tf_dic[config.TF_CONFIG_TILT_DEPTH_PITCH]
    config.TILT_YAW = tf_dic[config.TF_CONFIG_TILT_DEPTH_YAW]
    config.GROUNDCAM_YAW = tf_dic[config.TF_CONFIG_BASE_GROUNDCAM_YAW]
    config.GROUNDCAM_PITCH = tf_dic[config.TF_CONFIG_BASE_GROUNDCAM_PITCH]
    config.GROUNDCAM_ROLL = tf_dic[config.TF_CONFIG_BASE_GROUNDCAM_ROLL]

def open_file_with_sudo(filePath, command):
    command = os.popen("sudo -S {}/{}".format(filePath, command), 'w').write('Algo!@Robo#\$01%10^18\n')


def generate_idx_lst(idx, offset):
    idx_lst = range(idx - offset, idx + offset + 1)

    return idx_lst


def update_tf_dic(tf_dic, param, value):
    tf_dic[param] = value


def get_exact_range_and_angle_of_object_at_expected_angle(scam_msg, expected_angle, obj_to_find, num_of_indexes,
                                                          logger=None):
    # last_scam = headCam_calib.last_scam_msg

    if not scam_msg:
        raise Exception("Bad Scam Message!")

    angle_increment = scam_msg.angle_increment
    ranges = fix_scam_ranges_lst(scam_msg.ranges, scam_msg.angle_increment)
    num_of_scans = len(ranges)

    desired_dist = obj_to_find.distance
    search_at_index = int(expected_angle / angle_increment)
    idx_lst = generate_idx_lst(search_at_index, num_of_indexes)
    good_r_thetas_lst = []

    if logger:
        logger.debug("desired distance: {}".format(desired_dist))
        logger.debug("expected angle  : {}".format(expected_angle))

    for idx in idx_lst:
        if idx >= num_of_scans:
            idx -= num_of_scans
        r = round(ranges[idx], config.DIGITS_TO_ROUND)
        diff = abs(desired_dist - r)
        # if idx < 0:
        #     angle = round(angle_increment * (-idx),config.DIGITS_TO_ROUND)
        # else:
        angle = round(angle_increment * idx, config.DIGITS_TO_ROUND)
        if logger:
            logger.debug("  [{}]  range: {}   diff: {}  angle: {} ".format(idx, r, diff, angle))

        if diff < config.MIN_DIST_FROM_OTHER_OBJECTS:
            good_r_thetas_lst.append((r, angle))

    if good_r_thetas_lst:
        mid_idx = len(good_r_thetas_lst) / 2
        return good_r_thetas_lst[mid_idx]
    else:
        return None


def find_first_good_dist_in_lst(lst, desired_dist):
    for dist in lst:
        diff = abs(dist - desired_dist)
        if diff <= config.MIN_DIST_FROM_OTHER_OBJECTS:
            return dist

    return None


# ---------------------------------------------------------------------------------------------------------------
# Logger Class
# ---------------------------------------------------------------------------------------------------------------

class MyLoggerClass(object):

    def __init__(self, logFile, summaryFile=None, backupFile=None, mode="w+"):
        self.lock = threading.Lock()
        self.log_file_path = logFile
        self.log_file = open(logFile, mode)
        if summaryFile:
            self.summary_file_path = summaryFile
            self.summary_file = open(summaryFile, mode)
        else:
            self.summary_file = None

        self.runTime = get_curr_time_str()
        if backupFile:
            self.backup_file_path = "{}_{}".format(backupFile, self.runTime)
        else:
            self.backup_file_path = None
        self.stdout = sys.stdout
        sys.stdout = self

        self.write_initial_titles_to_files()

    def __del__(self):

        sys.stdout = self.stdout
        self.log_file.close()

        if self.summary_file:
            self.summary_file.close()

    def print_log_start(self):

        print "\nLogging Output To : {}".format(self.log_file_path)

        sleep(1)

    def print_log_saved_to_data(self):

        print "Saved log file at : \n   '{}'".format(self.log_file_path)

        sleep(1)

    def write_initial_titles_to_files(self):

        self.log_file.write("\nProject Name : {}"
                            "\nRun Time     : {}\n\n\n".format(config.PACKAGE, self.runTime))
        if self.summary_file:
            self.summary_file.write("\nProject Name : {}"
                                    "\nRun Time     : {}\n\n\n".format(config.PACKAGE, self.runTime))

    def write(self, data):

        with self.lock:
            self.log_file.write(data)
            # self.summary_file.write(data)
            self.stdout.write(data)

    def debug(self, str, funcName="", lineNumbe=""):

        with self.lock:
            strToPrint = "[debug ]  {}\n".format(str)

            self.log_file.write(strToPrint)

            if config.PRINT_LOG:  # print to stdout as well if debuging
                self.stdout.write(strToPrint)

    def info(self, str, funcName="", lineNumbe=""):

        self.log_file.write("[ info ]  {}\n".format(str))

    def critical(self, str, funcName="", lineNumbe=""):

        self.log_file.write("[ CRITICAL ]  {}\n".format(str))

    def log_param(**kwargs):
        print "{} : {}".format(kwargs.keys()[0], kwargs.values()[0])

    def create_log_backup(self):

        if not os.path.exists(config.LOGS_BACKUP_FOLDER_PATH):
            os.mkdir(config.LOGS_BACKUP_FOLDER_PATH)

        # print "\nSaving Backup Log At : \n\n  {}".format(self.backup_file_path)
        # ans = ask_user_a_question(usr_qustion)

        # if ans:
        try:
            copy_file(self.log_file_path, self.backup_file_path)
            print "\nCreated log backup at: \n     '{}'\n\n".format(self.backup_file_path)

        except Exception as ex:
            raise Exception("Error Saving Backup Log!")


def save_test_robot_name(robotNamevalue):
    try:
        file_ob = open(config.ROBOT_NAME_FILE_PATH, 'w+')
        if len(robotNamevalue.strip())==11:
            file_ob.write("{}".format(robotNamevalue))
        else:
            pass       
        file_ob.close()
    except Exception as ex:
        print ex.message
        raise Exception("Error Writing To Text File : {}".format(config.ROBOT_NAME_FILE_PATH))

def save_model_name():
    try:
        file_ob = open(config.MODULE_FILE_PATH, 'w+')
        if file_ob.read()=="DVT1" or file_ob.read()=="":
            file_ob.write("{}".format(config.MODLE_NAME))
            file_ob.close()
    except Exception as ex:
        print ex.message
        raise Exception("Error Writing To Text File : {}".format(config.MODULE_FILE_PATH))

def update_model_name(model_name):
    try:
        file_ob = open(config.MODULE_FILE_PATH, 'w+')
        if file_ob.read()=="DVT1" or file_ob.read()=="":
            file_ob.write("{}".format(model_name))
            file_ob.close()
    except Exception as ex:
        print ex.message
        raise Exception("Error Writing To Text File : {}".format(config.MODULE_FILE_PATH))

def get_model_name():
    try:
        model_name=""
        file_ob = open(config.MODULE_FILE_PATH, 'r+')
        model_name=file_ob.read()
        file_ob.close()
        return model_name
    except Exception as ex:
        print ex.message
        raise Exception("Error Writing To Text File : {}".format(config.MODULE_FILE_PATH))
# ---------------------------------------------------------------------------------------------------------------
# zmq subscriber and publisher
# ---------------------------------------------------------------------------------------------------------------
def get_topic_ports(topic_name):
    """
    Checks the topic ports for each topic_name as defined by zmqPublisher and zmqSubscriber.
    :param topic_name: String of a topic name
    :return: List of ports for the relevant topic_name
    """
    NODES_NUM = 17
    ports_lst = []
    defines_file_path = os.path.join(config.GENERIC_LIB_PATH, "defines.h")
    if config.SPECIAL_NODES[topic_name] in ["ZMQ_PORT_SYSCOMMAND_START_PORT", "ZMQ_PORT_HM_KA_START_PORT", "ZMQ_PORT_HM_START_PORT"]:
        with open(defines_file_path,'r') as f:
            lines = f.readlines()
            for line in lines:
                if config.SPECIAL_NODES[topic_name] in line:
                    start_port = int(re.search(r'\d+', line).group())
                    for item in range(start_port, start_port + NODES_NUM):
                        ports_lst.append(item)
                    print("topic_name: {}. ports_lst: {}".format(topic_name, ports_lst))
                    return ports_lst
        return []
def get_topic_port(topic_name):
    import os
    HOME_FOLDER = os.path.expanduser("~")
    line_number = 0
    port_start = 0
    with open(os.path.join(HOME_FOLDER, "workspace/Robox/ROS/ws/res/generic_lib/defines_topics.h"), 'r') as f:
        lines = f.readlines()
        for line in lines:
            line_number += 1
            if "#define" in line:
                if "/" in line:
                    import re
                    found = re.findall(r'"(.*?)"', line)
                    if found:
                        found = found[0]
                        #if ("/" + topic_name) == found:
                        if topic_name in found:
                            break

    with open(os.path.join(HOME_FOLDER, "workspace/Robox/ROS/ws/res/generic_lib/defines.h"), 'r') as p:
        lines = p.readlines()
        for line in lines:
            if "#define ZMQ_PORT_START_NUM " in line:
                for l in line.split():
                    if l.isdigit():
                        port_start = int(l)
                        break
                break
    print("topic_name: {}. port: {} port_start:{} line_number:{}".format(topic_name, str(port_start + line_number),port_start,line_number))
    return str(port_start + line_number)

def serialize_msg(msg):
    """Return a serialized string from a ROS message

    Parameters
    ----------
    - msg: a ROS message instance.
    """
    buf = StringIO()
    msg.serialize(buf)
    return buf.getvalue()


def deserialize_msg(str_msg, cls):
    """Return a ROS message from a serialized string

    Parameters
    ----------
    - str_msg: str, serialized message
    - cls: ROS message class, e.g. sensor_msgs.msg.LaserScan.
    """
    return cls().deserialize(str_msg)


def kill_inmotion_sdk_progresses():
    os.system('echo {}|sudo -S pkill -9 inmotion_cmd_*'.format(config.SUDO_PASSWORD))

def get_android_serial():
    tablete_serial=""
    command = "adb devices"
    adb_output = get_answer_from_cmd(command)
    adb_lines = adb_output.split("\n")
    for line in adb_lines[1:]:
        print "get_android_serial line:{}".format(line)
        if "device" in line and "emulator" not in line:
            tablete_serial=line.split()[0]
    print "Get serial number: [", tablete_serial, "]"
    return tablete_serial

def updateFileContent(file_name_path,input,line_number):
    try:
        f=open(file_name_path,'r+') 
        flist=f.readlines()
        flist[line_number]=input
        f=open(file_name_path,'w+')
        f.writelines(flist)
        f.close
    except Exception as ex:
        f.close
        raise ex

def getServerTime():
    #flex server
    host = '10.194.136.89'
    ntpClient = httplib.HTTPConnection(host)
    ntpClient.request("GET",'/')
    hostResponse = ntpClient.getresponse()
    dateAndTime = hostResponse.getheader('date')
    formatdateAndTime= time.strptime(dateAndTime[5:25], "%d %b %Y %H:%M:%S")
    # change timezone  GT+8
    chinaTime=time.localtime(time.mktime(formatdateAndTime)+8*60*60)
    chinaTimeFormat="%u%02u%02u%02u%02u%02u"%(chinaTime.tm_year,chinaTime.tm_mon,chinaTime.tm_mday,chinaTime.tm_hour,chinaTime.tm_min,chinaTime.tm_sec)
    return datetime.datetime.strptime(str(chinaTimeFormat),"%Y%m%d%H%M%S")
