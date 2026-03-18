#!/usr/bin/env python

# 



from utils import helpers, config
import os
import sys
import yaml
from time import sleep
import time

from test_objects import TestCylinder
from test_objects import TestWall
from test_objects import TestClass
import subprocess

class SensorBase: # parent class

    lst_of_calib_sensors = []

    # front_wall_obj = TestWall(name="Front_Wall",height=0.33,distance=3.0, min_angle= 6.19547, max_angle=0.05672, length=0.53) computer box
    front_wall_obj = TestWall(name="Front_Wall",height=0.33,distance=3.0, min_angle= 6.2003, max_angle=0.03620, length=0.38) #temi box

    back_cylinder_obj = TestCylinder(name=config.CYL_TURN_NAME,height=0.22, angle=3.08998, distance=1.05)
    back_left_cyl = TestCylinder(name = config.CYL_BACK_LEFT_NAME,height=0.22, angle=3.94250, distance=1.44)
    back_right_cyl = TestCylinder(name=config.CYL_BACK_RIGHT_NAME,height=0.22, angle= 2.216573, distance=1.87)
    big_head_cyl = TestCylinder(name=config.CYL_BIG_HEAD_CYL_NAME, height=0.91, angle=5.91, distance=2.2)
    small_left_cyl = TestCylinder(name=config.CYL_SMALL_LEFT_NAME, height=0.25, angle=0.39796, distance=2.23) #wide cyl far
    # front_right_cyl = TestCylinder(name="Front_Right",height=0.91, angle=0.3071, distance=1.64) #wide cyl near
    small_ground_cyl = TestCylinder(name=config.CYL_SMALL_GROUND_NAME,height=0.25, angle=0.59137,distance=0.5)

    def __init__(self, sensor_name,robot_name):

        self.robot_name = robot_name

        self.sensor_name = sensor_name

        # self.sensor_name = sensor_name
        self.sensor_tests_results = False

        self.output_folder = "{}/{}/".format(config.PROJECT_PATH,self.sensor_name)
        self.pickle_folder = "{}/Pickle Files/".format(self.output_folder)
        self.recorded_sessions_folder = "{}/{}/".format(config.BAG_FILES_PATH,self.sensor_name)

        self.launch_file_name = "{}_calibration.launch".format(self.sensor_name)
        self.summary_file = "{}/{} [summary]".format(self.output_folder, self.sensor_name)
        self.pickle_file = "{}/{} [pickle]".format(self.pickle_folder, self.sensor_name)
        self.log_file = "{}/{} [log]".format(self.output_folder, self.sensor_name)
        self.log_backup_file = "{}/{}_{}".format(config.LOGS_BACKUP_FOLDER_PATH,self.robot_name,self.sensor_name)
        # self.recorded_bag_file = "{}/{}.bag".format(self.recorded_sessions_folder,)
        self.calibration_log_file = "{}/{}/{}_calibration_log".format(config.PROJECT_PATH,self.sensor_name,self.sensor_name)
        self.tf_config_backup_file_path = "{}/tf_{}.txt".format(config.TF_CONFIG_BACKUP_FILES_PATH, self.robot_name)
        self.tf_config_robot_file_path = "{}/{}".format(config.ROBOT_CONFIG_FOLDER_PATH,config.TF_CONFIG_FILE_NAME)
        self.calibration_file_path = "{}/calibrate_{}.py".format(config.PYTHON_FILES_PATH,sensor_name.lower())
        self.ok_file = "{}/{}_OK".format(self.output_folder,self.sensor_name)
        self.logger = None
        self.stop_sensor_tests = False
        self.terminals = []
        self.lst_of_sensor_tests = []
        self.tf_dic = {}
        self.has_calibration_log_file = False
        self.goto_command_publisher = None

        self.init_parameters()


        self.lst_of_calib_sensors.append(self)


    def init_parameters(self):

        if config.READ_OBJECTS_FROM_CSV_FILE:
            self.update_objects_location_from_csv() # load new objects parameters from csv

        self.create_new_folders()
        self.create_file_logger()
        self.load_tf_parameters()

    def update_objects_location_from_csv(self):
        if config.TEST_MODE == config.TEST_MODE_OFFICE:
            self.objects_dic = helpers.read_csv_to_dic(config.OBJECTS_CSV_FILE_OFFICE_PATH,"name")
        else:
            self.objects_dic = helpers.read_csv_to_dic(config.OBJECTS_CSV_FILE_PATH,"name")
        # self.objects_dic = helpers.read_csv_to_dic('test_file.csv',"name")
        curr_objects_names = [obj.name for obj in TestCylinder.lst_of_test_objects]
        try:
            for obj_name,values in self.objects_dic.items():
                if obj_name not in curr_objects_names:
                    continue # this is a known cyl but not in current setting
                if obj_name == config.CYL_TURN_NAME:
                    self.back_cylinder_obj.distance = values["distance"]
                    self.back_cylinder_obj.height = values["height"]
                    self.back_cylinder_obj.angle = values['angle']
                elif obj_name == config.CYL_BACK_LEFT_NAME:
                    self.back_left_cyl.distance = values["distance"]
                    self.back_left_cyl.height = values["height"]
                    self.back_left_cyl.angle = values['angle']
                elif obj_name == config.CYL_BACK_RIGHT_NAME:
                    self.back_right_cyl.distance = values["distance"]
                    self.back_right_cyl.height = values["height"]
                    self.back_right_cyl.angle = values['angle']
                elif obj_name == config.CYL_BIG_HEAD_CYL_NAME:
                    self.big_head_cyl.distance = values["distance"]
                    self.big_head_cyl.height = values["height"]
                    self.big_head_cyl.angle = values['angle']
                elif obj_name == config.CYL_SMALL_LEFT_NAME:
                    self.small_left_cyl.distance = values["distance"]
                    self.small_left_cyl.height = values["height"]
                    self.small_left_cyl.angle = values['angle']
                elif obj_name == config.CYL_SMALL_GROUND_NAME:
                    self.small_ground_cyl.distance = values["distance"]
                    self.small_ground_cyl.height = values["height"]
                    self.small_ground_cyl.angle = values['angle']
                elif obj_name == config.FRONT_WALL_NAME:
                    self.front_wall_obj.distance = values["distance"]
                    self.front_wall_obj.height = values["height"]
                    self.front_wall_obj.length = values["length"]
                    self.front_wall_obj.min_angle = values['min_angle']
                    self.front_wall_obj.max_angle = values['max_angle']

                else:
                    raise Exception("Object '{}' Not Found in Current Objects List".format(obj_name))

        except KeyError as ex:
            print "\Error loading CSV values.\nFix the '{}' file and try again".format(config.OBJECTS_CSV_FILE_PATH)
            raise ex

    def start_sensor_test(self):

        print "\n\n"
        helpers.print_asterix_line()
        print "STARTING CALIBRATION TESTS FOR - {} - ON ROBOT - {} ".format(self.sensor_name,self.robot_name)
        helpers.print_asterix_line()

    def finish_sensor_test(self):

        print "\n\n"
        helpers.print_asterix_line()
        print "FINISHED CALIBRATION TESTS FOR - {} - ON ROBOT - {} ".format(self.sensor_name,self.robot_name)
        helpers.print_asterix_line()

    def restart_sensor_test(self):

        print "\n\n"
        helpers.print_asterix_line()
        print "RESTARTING CALIBRATION TESTS FOR - {} - ON ROBOT - {} ".format(self.sensor_name,self.robot_name)
        helpers.print_asterix_line()

    def start_sensor_calibration(self):

        print "\n\n"
        helpers.print_asterix_line()
        print "Calibrating - {} - ON ROBOT - {} ".format(self.sensor_name,self.robot_name)
        helpers.print_asterix_line()

    def finish_sensor_calibration(self):

        print "\n\n"
        helpers.print_asterix_line()
        print "Finished calibrating - {} - ON ROBOT - {} ".format(self.sensor_name,self.robot_name)
        helpers.print_asterix_line()

    def cancel_sensor_calibration(self):

        print "\n\n"
        helpers.print_asterix_line()
        print "Cancelling calibration - {} - ON ROBOT - {} ".format(self.sensor_name,self.robot_name)
        helpers.print_asterix_line()

    def create_new_folders(self):

        if not os.path.exists(config.AUTOMATION_FOLDER_PATH):
            os.makedirs(config.AUTOMATION_FOLDER_PATH)

        if not os.path.exists(config.PROJECT_PATH):
            os.makedirs(config.PROJECT_PATH)

        # if not os.path.exists(config.PROJECT_PATH + self.robot_name):
        #     os.makedirs(config.PROJECT_PATH + self.robot_name)

        if not os.path.exists(self.output_folder):
            os.makedirs(self.output_folder)

        if not os.path.exists(self.pickle_folder):
            os.makedirs(self.pickle_folder)

        if not os.path.exists(self.recorded_sessions_folder):
            os.makedirs(self.recorded_sessions_folder)

        if not os.path.exists(config.BAG_FILES_FOLDER):
            os.makedirs(config.BAG_FILES_FOLDER)

        if not os.path.exists(config.BAG_FILES_PATH):
            os.makedirs(config.BAG_FILES_PATH)

        if not os.path.exists(self.recorded_sessions_folder):
            os.makedirs(self.recorded_sessions_folder)


    def print_calibration_params(self):

        pass
        #virtual

    def validate_calibration(self):

        print "\n\nChecking if {} was calibrated for this robot...\n".format(self.sensor_name)
        sleep(1)

        if self.has_calibration_log_file:

            print "\n  **  This {} Sensor was calibrated  **\n".format(self.sensor_name)
            print "   Last Calibrated on    : {}\n".format(time.ctime(os.path.getmtime(self.calibration_log_file)))
            self.print_calibration_params()
            sleep(1)
            return


        usr_msg = "This {} sensor has yet been calibrated!\nPlease Calibrate Sensor Now!\n".format(self.sensor_name)
        usr_msg += "\nFollow the calibration instruction."
        # usr_msg = " The {} sensor is not well calibrated!\nPlease Re-Calibrate!".format(self.sensor_name)

        # helpers.print_dashed_line()

        usr_ans = helpers.ask_user_a_question(usr_msg)

        if usr_ans:

            os.system("python {} {}".format(self.calibration_file_path, self.robot_name))

            restore_setup_msg = "In order to properly test the {} sensor,\n".format(self.sensor_name) + \
                                "Please return the boxes and cylinders to the original setup."

            ans = helpers.ask_user_to_do_something(restore_setup_msg)
            if not ans:
                raise Exception("Tests Cancelled By User!")

        else:
            print "\n\nCancelling Pre-Calibration...\n\n"

    def offer_recalibration(self):

        if not self.check_if_need_to_re_calibrated():

            # print "\n  This {} Sensor Is Calibrated  \n".format(self.sensor_name)
            # self.print_calibration_params()
            # sleep(1)
            return

        # print "\n\nChecking if {} needs to be Re-Calibrated...\n".format(self.sensor_name)
        # sleep(1)

        usr_msg = "This {} sensor Might need to be Re-Calibrated.\n".format(self.sensor_name)
        usr_msg += "Re-Calibrating the sensor now.\n".format(self.sensor_name)

        usr_ans = helpers.ask_user_a_question(usr_msg)

        if usr_ans:

            os.system("python {} {}".format(self.calibration_file_path, self.robot_name))

        else:
            print "\n\nCancelling Re-Calibration...\n\n"

    def check_if_need_to_re_calibrated(self):

        pass #virtual

    def are_all_tests_ok(self):

        self.sensor_tests_results = True

        for test in self.lst_of_sensor_tests:
            if not test.is_successful:
                self.sensor_tests_results = False

        return self.sensor_tests_results


    def print_sensor_results(self):

        print "\n"
        helpers.print_dashed_line()

        print "{}  - FINAL TESTS RESULTS ON ROBOT - {}:\n".format(self.sensor_name.upper(),self.robot_name)

        for test in self.lst_of_sensor_tests:

            print "    {:<30} : {}".format(test.test_name,test.is_successful)

        if self.sensor_tests_results:
            print "\n\n\n{} SENSOR -  OK :)".format(self.sensor_name)
        else:
            print "\n\n\n{} SENSOR -  FAILED !".format(self.sensor_name.upper())

        helpers.print_dashed_line()
    
    def summary_result_to_ui(self):
        if len(self.lst_of_sensor_tests)==0:
            self.log_to_screen("")
            return
        s = "=" * 50

        s += "\n{}  - FINAL TESTS RESULTS ON ROBOT - {}:\n".format(self.sensor_name.upper(),self.robot_name)

        for test in self.lst_of_sensor_tests:

            s += "\n    {:<30} : {}".format(test.test_name,test.is_successful)

        if self.sensor_tests_results:
            s += "\n\n\n{} SENSOR -  OK :)".format(self.sensor_name)
            if self.sensor_name==config.GROUNDCAM_SENSOR_NAME:
                helpers.launch_ground_tof_nodes()
        else:
            s += "\n\n\n{} SENSOR -  FAILED !".format(self.sensor_name.upper())

        # helpers.print_dashed_line()
        self.log_to_screen(s)
        


    def create_file_logger(self):

        #To erase the log file and create a new one every run
        # if os.path.exists(self.log_file):
        #     os.remove(self.log_file)

        #create the logger and make it global
        # self.logger = helpers.start_log_session(self.log_file, self.project_name)
        # logger = self.logger

        self.logger = helpers.MyLoggerClass(self.log_file,self.summary_file,self.log_backup_file,"w+")
        #To output print stdout to the logfile as well
        # self.tee = helpers.Tee(self.summary_file,"a+")

    def load_tf_parameters(self):

        self.tf_dic = helpers.read_text_dictionary_file_into_dic(self.tf_config_robot_file_path)

        if self.tf_dic:
            config.ANGLE_OFFSET = - self.tf_dic[config.TF_CONFIG_ANGLE_OFFSET]
            config.TILT_YAW = self.tf_dic[config.TF_CONFIG_TILT_DEPTH_YAW]
            config.TILT_PITCH = self.tf_dic[config.TF_CONFIG_TILT_DEPTH_PITCH]
            config.GROUNDCAM_YAW = self.tf_dic[config.TF_CONFIG_BASE_GROUNDCAM_YAW]
            config.GROUNDCAM_PITCH = self.tf_dic[config.TF_CONFIG_BASE_GROUNDCAM_PITCH]
            config.GROUNDCAM_ROLL = self.tf_dic[config.TF_CONFIG_BASE_GROUNDCAM_ROLL]

        else:
            raise Exception("Could not locate file '{}' at:\n {}".format(config.TF_CONFIG_FILE_NAME,
                                                                         config.ROBOT_CONFIG_FOLDER_PATH))

        if os.path.isfile(self.calibration_log_file):
            self.has_calibration_log_file = True

    def run_all_tests(self):

        # try:

        for test in self.lst_of_sensor_tests:

            if test.stop_test:
                return

            if config.PRINT_LOG:
                test.print_start_test()

            test.start_test()

            if not test.stop_test:
                # print "\n\nAnalyzing Results...\n\n"
                # sleep(1)
                test.analyze_results()
            if not test.stop_test:
                test.print_test_results()
                test.send_test_result_to_ui()
            if not test.stop_test:
                test.print_test_summary()
            if not test.stop_test:
                test.print_errors_lst()
            if not test.stop_test:
                pass
                # test.serialize_object_to_file()    -----FIX SERIALIZATION
            if not test.stop_test:
                helpers.print_dashed_line()

            sleep(2)

            if test.stop_test:
                test.print_start_test()
                test.print_errors_lst()
                test.serialize_object_to_file()
                helpers.print_dashed_line()

        self.are_all_tests_ok()

            # except Exception as ex:
        #     self.exception_routine(ex)


    def save_ok_file(self):

        if self.sensor_tests_results:
            file_ob = open(self.ok_file,'w')
            file_ob.close()
        else:
            if os.path.exists(self.ok_file):
                os.remove(self.ok_file)



    def exception_routine(self,ex):

        helpers.print_dashed_line()
        print "\n\n***ERROR!***\n\n"

        print "\nError In {}:".format(self.sensor_name)
        print "\n  - {}\n".format(ex.message)
        lines = []
        lines.append(sys.exc_info()[-1].tb_lineno)
        next_line = sys.exc_info()[-1].tb_next
        while next_line != None:
            lines.append(next_line.tb_lineno)
            next_line = next_line.tb_next

        # print ex.message
        print '\nError on line {}'.format(lines), type(ex)

        helpers.kill_terminals(self.terminals)

        helpers.print_dashed_line()


if __name__ == "__main__":

    print "\n\nThis is an interface file. Class decleration only\n\n"