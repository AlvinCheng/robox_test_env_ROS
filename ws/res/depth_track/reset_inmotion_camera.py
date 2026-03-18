
import os
import getpass
import subprocess
import sys

USERNAME = getpass.getuser()

SUDO_PASS_INTEL = 1

#SUDO_PASS_SOM = "'" + str(sys.argv[2]) + "'"#  @ todo - fix this issue
SUDO_PASS_SOM = "'" + "Algo!@Robo#$01%10^18" +  "'"
GET_ARCH = subprocess.Popen("uname -m", shell=True, stdout=subprocess.PIPE).stdout

ARCH=str(os.popen('uname -m').read())

SOM_ARCH = "aarch64"

if (ARCH[:-1] == "aarch64"):
    SUDO_PASS = SUDO_PASS_SOM
else:
    SUDO_PASS = SUDO_PASS_INTEL

GROUND_CAMERA_SYMLINK = "groundcam"
HEAD_CAMERA_SYMLINK = "headcam_depth"

USBRESET_FILE_PATH = "/home/{}/".format(USERNAME)

class ResetCamera():

    UDEVADM_COMMAND = "udevadm info -a -n "

    PORT_SEARCH_LINE = "ATTRS{devnum}=="
    BUS_SEARCH_LINE = "ATTRS{busnum}=="

    def __init__(self,symlink_name):

        self.symlink_name = symlink_name

        self.cam_info = ""

        self.busNum = 0
        self.portNum = 0
        self.command_string = ""
        self.cmd_ans = 0

    def generate_camera_info(self):

        command_str = "{} {}".format(self.UDEVADM_COMMAND,self.symlink_name)

        # os.system(command_str)

        self.cam_info = subprocess.check_output(command_str, shell=True)

    def get_bus_and_port_info(self):

        bus_num_idx_start = self.cam_info.find(self.BUS_SEARCH_LINE) + len(self.BUS_SEARCH_LINE) + 1
        bus_num_idx_end = self.cam_info.find('\"',bus_num_idx_start)
        self.busNum = self.cam_info[bus_num_idx_start : bus_num_idx_end]

        port_num_idx_start = self.cam_info.find(self.PORT_SEARCH_LINE) + len(self.PORT_SEARCH_LINE) + 1
        port_num_idx_end = self.cam_info.find('\"',port_num_idx_start)
        self.portNum = self.cam_info[port_num_idx_start : port_num_idx_end]

    def create_command_string(self):

        busNum_str = str(self.busNum).zfill(3)
        portNum_str = str(self.portNum).zfill(3)

        self.command_string = "echo {} | sudo -S ./usbreset /dev/bus/usb/{}/{}".format(SUDO_PASS,busNum_str,portNum_str)
    def reset_camera(self):

        os.chdir(USBRESET_FILE_PATH)
	print "CMD - {}".format(self.command_string)
        self.cmd_ans = os.system(self.command_string)
	if self.cmd_ans != 0:
	    sys.exit(1)

    def main(self):

        self.generate_camera_info()
        self.get_bus_and_port_info()
        self.create_command_string()
        self.reset_camera()

if __name__ == "__main__":
    
    if len(sys.argv) != 2:
        print "\nWrong number of arguements! enter only symlink name! Exiting...\n"
	sys.exit(1)
    CAMERA_SYMLINK = sys.argv[1]
    if CAMERA_SYMLINK != GROUND_CAMERA_SYMLINK and CAMERA_SYMLINK != HEAD_CAMERA_SYMLINK:
        print "\nBad Symlink Val! Exiting...\n"
	sys.exit(1)

    reset_camera_obj = ResetCamera(CAMERA_SYMLINK)
    reset_camera_obj.main()
  

