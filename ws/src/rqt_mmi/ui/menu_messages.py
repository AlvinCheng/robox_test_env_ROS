from PyQt5.QtGui import QIcon
from PyQt5.QtWidgets import QMenu, QAction
from utils import helpers, config
import os
import subprocess
from utils.robox_helpers import RoboxHelpers
from time import sleep

class MessagesMenu(QMenu):

    def __init__(self, context):
        super(MessagesMenu, self).__init__("&Messages", context)
        self.roboxHelper = RoboxHelpers()
        self.show_up()

    def check_topic(self, topic):
        command = 'python /home/ninetripod/workspace/Robox/ROS/ws/res/zmq_framework_debug/zmq_echo.py {};sleep 10'.format(topic)
        terminal = ['xterm', '-e', 'cd {}; {}'.format(config.ROS_WS_FOLDER, command)]
        # print "terminal command:{}".format(terminal)
        subprocess.Popen(terminal, stdout=subprocess.PIPE, stderr=subprocess.PIPE, stdin=subprocess.PIPE) 

    def encoders_check(self):
        self.roboxHelper.pub_sys_command(config.SYSCOMMAND_ENABLE_MOTHERBOARD_DEBUG)
        sleep(3)
        self.check_topic("/Motherboard/mbDebugStatus")
        self.check_topic("/Motherboard/mbAdvanceStatus")

    def tilt_check(self):
        self.check_topic("/Tilt/advance_status")

    def head_check(self):
        self.check_topic("/Head/advanceStatus")

    def bottom_tof_check(self):
        self.check_topic("/TOF_bottom/samples")

    def back_tof_check(self):
        self.check_topic("/Tilt/tof")

    def lidar_check(self):
        self.check_topic("/scam")


    def show_up(self):
        encodersAction = QAction('&Encoders', self)
        encodersAction.triggered.connect(self.encoders_check)
        self.addAction(encodersAction)

        tiltAction = QAction('&Tilt', self)
        tiltAction.triggered.connect(self.tilt_check)
        self.addAction(tiltAction)

        headAction = QAction('&Head', self)
        headAction.triggered.connect(self.head_check)
        self.addAction(headAction)

        bottomTOFAction = QAction('&BottomTOF', self)
        bottomTOFAction.triggered.connect(self.bottom_tof_check)
        self.addAction(bottomTOFAction)


        backTOFAction = QAction('&BackTOF', self)
        backTOFAction.triggered.connect(self.back_tof_check)
        self.addAction(backTOFAction)

        lidarAction = QAction('&Lidar', self)
        lidarAction.triggered.connect(self.lidar_check)
        self.addAction(lidarAction)