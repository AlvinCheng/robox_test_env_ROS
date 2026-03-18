import argparse
import numpy as np

import matplotlib.pyplot as plt
from time import sleep
from matplotlib import cm
from matplotlib.ticker import LinearLocator, FormatStrFormatter
from mpl_toolkits.mplot3d import Axes3D
from threading import Thread

MIN_ITERATIONS_TO_PRINT = 100

STR_TO_FULL_PROCESS_NAME_DIC = {
    "pbledmic_node"   : "pbledmic",
    "depth_node"      : "depth",
    "motherboard_nod" : "motherboard",
    "ground_camera_p" : "ground camera",
    "robot_manager_n" : "robot manager",
    "tilt_node"       : "tilt",
    "cartographer_no" : "cartographer",
    "cartographer_na" : "global mapping",
    "path_plan_node"  : "path_plan",
    "monitor_wd_node" : "monitor WD",
    "docking_node"    : "docking",
    "command_parser_" : "command parser",
    "local_obs_map_n" : "local obs map",
    "health_monitor_" : "health monitor",
    "tof_bottom_node" : "tof bottom",
    "lidar_node"    : "lidar",
    "dynamic_trackin" : "dynamic tracking",

}

NODES_TO_PLOT = ["global mapping","cartographer","depth","motherboard","pbledmic"]
NODES_LST = [STR_TO_FULL_PROCESS_NAME_DIC[x] for x in STR_TO_FULL_PROCESS_NAME_DIC]




def plot(dic):

    times = xrange(0,len(dic.values()))
    x_list = []
    y_list = []
    float_times = [float(time) for time in times]
    for time in times:
        x_list.append(dic[time]["pos"].x)
        y_list.append(dic[time]["pos"].y)
    fig = plt.figure()
    ax = fig.add_subplot(111, projection='3d')

    ax.plot(x_list, y_list, float_times)


def draw_dic(dic):
    thread = Thread(target=plot, args=[dic])
    thread.setDaemon(True)
    thread.start()




class TopLogLine:

    LOG_LINES_OBJECTS = []
    IRRELEVANT_PROCESS_NAME = ["ps", "top", "sshd"]

    def __init__(self, name, user, cpu, mem, run_time, core, threads):

        self.name = name
        self.run_time = run_time
        self.user = user
        self.cpu = cpu
        self.mem = mem
        self.core = core
        self.threads = threads

        TopLogLine.LOG_LINES_OBJECTS.append(self)

class TopIteration:

    all_iteration_objects = []
    num_of_iterations = 1
    IDX_CPU = 0
    IDX_MEM = 1
    IDX_RUNTIME = 2
    IDX_CORE = 3
    IDX_THREADS = 4

    def __init__(self ):

        self.num = TopIteration.num_of_iterations
        self.nodes_data = {}
        self.reset_dic()

        TopIteration.all_iteration_objects.append(self)
        TopIteration.num_of_iterations += 1

    def reset_dic(self):

        for node in NODES_LST:
            self.nodes_data[node] = {}
            self.nodes_data[node][TopIteration.IDX_CPU] = 0.0
            self.nodes_data[node][TopIteration.IDX_MEM] = 0.0
            self.nodes_data[node][TopIteration.IDX_RUNTIME] = 0.0
            self.nodes_data[node][TopIteration.IDX_CORE] = 0
            self.nodes_data[node][TopIteration.IDX_THREADS] = 0

    def add_line(self, log_line):

        node_name = log_line.name

        if node_name not in self.nodes_data:
            self.nodes_data[node_name] = {}

        self.nodes_data[node_name][TopIteration.IDX_CPU] = log_line.cpu
        self.nodes_data[node_name][TopIteration.IDX_MEM] = log_line.mem
        self.nodes_data[node_name][TopIteration.IDX_RUNTIME] = log_line.run_time
        self.nodes_data[node_name][TopIteration.IDX_CORE] = log_line.core + 1 # from 1 to 6
        self.nodes_data[node_name][TopIteration.IDX_THREADS] = log_line.threads

class NodeCpuAnalyzer:


    def __init__(self):

        self.cpu_dic = {}
        self.mem_dic = {}
        self.run_time_dic = {}
        self.cores_dic = {}
        self.threads_dic = {}

        self.curr_iteration = 0
        self.curr_iteration_objects = []


    def parse_file(self,file_path):

        print "Parsing File - {}".format(file_path)

        USER_INDEX = 1
        CPU_INDEX = 2
        MEM_INDEX = 3
        NAME_INDEX = 4
        THREADS_INDEX = 5
        CORE_INDEX = 6
        TIME_INDEX = 7

        file_obj = open(file_path)
        lines = file_obj.readlines()
        curr_iteration_obj = None

        for line in lines:

            try:

                if "top" == line[:3]:
                    curr_iteration_obj = TopIteration()
                    continue
                if line == "\n":
                    continue
                if not line.lstrip()[0].isdigit():
                    continue

                items = line.split()
                process_name = items[NAME_INDEX]
                process_name = process_name.strip("\n")

                # ignore processes that are not in list
                if process_name not in STR_TO_FULL_PROCESS_NAME_DIC:
                    continue
                else:
                    name = STR_TO_FULL_PROCESS_NAME_DIC[process_name]

                cpu = round(float(items[CPU_INDEX]), 2)
                mem = round(float(items[MEM_INDEX]), 2)
                user = items[USER_INDEX]
                time = int(items[TIME_INDEX].split(":")[0])
                core = int(items[CORE_INDEX])
                threads = int(items[THREADS_INDEX])

                log_line = TopLogLine(name, user, cpu, mem, time, core,threads)

                curr_iteration_obj.add_line(log_line)

            except Exception as ex:
                print "\n\n-------------"
                print "*** Err parsing data : {} - {} ***".format(type(ex), ex.message)
                print line
                print "-------------\n\n"

    def classify_data_into_dics(self):

        print "Classifying data into dictionaries..."

        for iteration in TopIteration.all_iteration_objects:

            for process_name in iteration.nodes_data:

                # cpu dic
                if process_name not in self.cpu_dic:
                    self.cpu_dic[process_name] = []
                self.cpu_dic[process_name].append(iteration.nodes_data[process_name][iteration.IDX_CPU])

                # mem dic
                if process_name not in self.mem_dic:
                    self.mem_dic[process_name] = []
                self.mem_dic[process_name].append(iteration.nodes_data[process_name][iteration.IDX_MEM])

                #run time dic
                if process_name not in self.run_time_dic:
                    self.run_time_dic[process_name] = []
                self.run_time_dic[process_name].append(iteration.nodes_data[process_name][iteration.IDX_RUNTIME])

                #cores dic
                if process_name not in self.cores_dic:
                    self.cores_dic[process_name] = []
                self.cores_dic[process_name].append(iteration.nodes_data[process_name][iteration.IDX_CORE])

                #cores dic
                if process_name not in self.threads_dic:
                    self.threads_dic[process_name] = []
                self.threads_dic[process_name].append(iteration.nodes_data[process_name][iteration.IDX_THREADS])

    @staticmethod
    def print_avg_data(dic):

        sorted_dic = {}
        for process_name, data_vec in dic.items():

            data_len = len(data_vec)
            avg_data = round(np.mean(data_vec),2)
            sorted_dic[process_name] = (avg_data, data_len)

        for process_name in sorted(sorted_dic, key=sorted_dic.get, reverse=True):
            avg_data = sorted_dic[process_name][0]
            data_len = sorted_dic[process_name][1]

            # if data_len < MIN_ITERATIONS_TO_PRINT:
            #     continue

            print " {:<18} - {:<6} ({})".format(process_name,avg_data ,data_len)

    def print_main_core(self):

        sorted_dic = {}
        for process_name, data_vec in self.cores_dic.items():
            data_len = len(data_vec)
            counts = np.bincount(data_vec)
            sorted_dic[process_name] = (np.argmax(counts), data_len)

        for process_name in sorted(sorted_dic, key=sorted_dic.get, reverse=True):
            avg_data = sorted_dic[process_name][0]
            data_len = sorted_dic[process_name][1]

            # if data_len < MIN_ITERATIONS_TO_PRINT:
            #     continue

            print " {:<18} - {:<6} ({})".format(process_name, avg_data, data_len)

    def print_max_run_time(self):

        sorted_dic = {}
        for process_name, data_vec in self.run_time_dic.items():
            data_len = len(data_vec)
            sorted_dic[process_name] = (np.max(data_vec), data_len) # print last run time reading

        for process_name in sorted(sorted_dic, key=sorted_dic.get, reverse=True):
            avg_data = sorted_dic[process_name][0]
            data_len = sorted_dic[process_name][1]

            # if data_len < MIN_ITERATIONS_TO_PRINT:
            #     continue

            print " {:<18} - {:<6} ({})".format(process_name, avg_data, data_len)

    def print_data(self):

        print "\n\nPrinting Data -  {} Iterations ".format(TopIteration.num_of_iterations)

        print "\n\nAverage CPU Data: \n"
        self.print_avg_data(self.cpu_dic)

        print "\n\nAverage Mem Data: \n"
        self.print_avg_data(self.mem_dic)

        print "\n\nAverage Cores Data: \n"
        self.print_main_core()

        print "\n\nTotal Run Time Data: \n"
        self.print_max_run_time()

        print "\n\nAverage Threads Data: \n"
        self.print_avg_data(self.threads_dic)

    def plot_cpu_data(self):

        x = range(1, TopIteration.num_of_iterations)

        for node, data in self.cpu_dic.items():
            if node in NODES_TO_PLOT:
                plt.plot(x, data, label=node)

        # naming the x axis
        plt.xlabel('Time (Seconds)')
        # naming the y axis
        plt.ylabel('Cpu (%)')
        # giving a title to my graph
        plt.title('Nodes CPU Usage')

        # show a legend on the plot
        plt.legend()

        # function to show the plot
        plt.show()

    def plot_cores_data(self):

        x = range(1, TopIteration.num_of_iterations)

        for node, data in self.cores_dic.items():
            if node in NODES_TO_PLOT:
                plt.plot(x, data, label=node)

        # naming the x axis
        plt.xlabel('Time (Seconds)')
        # naming the y axis
        plt.ylabel('Cores Number')
        # giving a title to my graph
        plt.title('Nodes Core Usage')

        # show a legend on the plot
        plt.legend()

        # function to show the plot
        plt.show()


if __name__ == "__main__":


    parser = argparse.ArgumentParser()
    parser.add_argument("-p", "--path", help="set file path")
    parser.add_argument("-c", "--cores", help="set core analysis option")

    analyze_cores = True

    # read arguments from the command line
    args = parser.parse_args()

    # check for -e or --env
    if not args.path:
        raise Exception("\n\nPlease set CPU log file path\n\n")
    if not args.cores:
        analyze_cores = False

    NODE_CPU_LOG_FILE = args.path

    print "\n\nRunning CPU Analyzer...\n"

    obj = NodeCpuAnalyzer()
    obj.parse_file(NODE_CPU_LOG_FILE)
    obj.classify_data_into_dics()
    obj.print_data()
    obj.plot_cpu_data()

    if analyze_cores:
        obj.plot_cores_data()


