from PyQt5.QtGui import QIcon
from PyQt5.QtWidgets import QMenu, QAction
from utils import helpers, config
import os
import subprocess
from utils.robox_helpers import RoboxHelpers
from utils.Rviz_helpers import RvizHelpers
from time import sleep

class ToolsMenu(QMenu):
    def __init__(self, context):
        super(ToolsMenu, self).__init__("&Tools", context)
        self.context=context
        self.roboxHelper = RoboxHelpers()
        self.rvizHelper=RvizHelpers()
        self.show_up()

    def installZMQCall(self):
        helpers.run_script(os.path.join(config.ROOT_DIR, 'scripts', 'install_zeromq.sh; sleep 30'))

    def rvizCall(self):
        sleep(3)
        self.rvizHelper.start()
        

    def enableNTP(self):
        helpers.run_script(os.path.join(config.ROOT_DIR, 'scripts', 'enable_ntp.sh; sleep 30'))

    def enableNetwork(self):
        command = "echo 'Algo!@Robo#$01%10^18' | sudo -S systemctl enable NetworkManager"
        terminal = ['xterm', '-e', 'cd {}; {}'.format(config.ROS_WS_FOLDER, command)]
        # print "terminal command:{}".format(terminal)
        subprocess.Popen(terminal, stdout=subprocess.PIPE, stderr=subprocess.PIPE, stdin=subprocess.PIPE) 
        command = "echo 'Algo!@Robo#$01%10^18' | sudo -S service network-manager restart"
        terminal = ['xterm', '-e', 'cd {}; {}'.format(config.ROS_WS_FOLDER, command)]
        # print "terminal command:{}".format(terminal)
        subprocess.Popen(terminal, stdout=subprocess.PIPE, stderr=subprocess.PIPE, stdin=subprocess.PIPE) 

    def enableForceTest(self):
        #config.TEST_MODE=config.TEST_MODE_FORCE
        config.TEST_MODE_FORCE =True
        self.context.enableQlistWidgetItems(self.context._widget.listWidget)
        #self.context.validateRobotSN(self.context._widget.robotTextEdit.text())
        self.context._widget.deploy_robox_button.setEnabled(True)
        self.context._widget.upload_pushButton.setEnabled(True)
        self.context._widget.SECTION_TESTING_button.setEnabled(True)
        self.context._widget.smt_testbtn.setEnabled(True)
        self.context._widget.HeadTestBtn.setEnabled(True)

    def openHeadCamTOF(self):
        self.roboxHelper.kill_robot_nodes(config.HEAD_CAMERA_NODE_NAME)
        self.roboxHelper.kill_inmotion_sdk_progresses()
        command = "~/sdk/bin/{}".format(config.SDK_HEAD_CAM_EXAMPLE_FILE_NAME)
        terminal = ['xterm', '-e', command]
        subprocess.Popen(terminal, stdout=subprocess.PIPE, stderr=subprocess.PIPE, stdin=subprocess.PIPE) 
        


    def openGroundCamTOF(self):
        self.roboxHelper.kill_robot_nodes(config.GROUND_CAMERA_NODE_NAME)
        self.roboxHelper.kill_inmotion_sdk_progresses()
        command = "~/sdk/bin/{}".format(config.SDK_GROUND_CAM_EXAMPLE_FILE_NAME)
        terminal = ['xterm', '-e', command]
        subprocess.Popen(terminal, stdout=subprocess.PIPE, stderr=subprocess.PIPE, stdin=subprocess.PIPE) 

    def openHeadRGB(self):
        os.system("echo {} | sudo -S killall -9 guvcview".format(config.SUDO_PASSWORD))
        self.roboxHelper.kill_robot_nodes(config.HEAD_CAMERA_NODE_NAME)
        command = "guvcview -w 3 -d /dev/headcam_rgb -f YUYV -x 720x480"
        terminal = ['xterm', '-e', command]
        subprocess.Popen(terminal, stdout=subprocess.PIPE, stderr=subprocess.PIPE, stdin=subprocess.PIPE)

    def ResolutionScreen(self):
        command = "sh /home/ninetripod/workspace/Robox/ROS/ws/src/rqt_mmi/scripts/screen_resolution.sh"
        terminal = ['xterm', '-e', command]
        subprocess.Popen(terminal, stdout=subprocess.PIPE, stderr=subprocess.PIPE, stdin=subprocess.PIPE) 

    def enableAutoTest(self):
        config.AUTO_TEST =True


        

    def show_up(self):
        # Create new action
        rvizAction = QAction('&Rviz', self)
        rvizAction.setShortcut('Ctrl+R')
        rvizAction.setStatusTip('Check Rviz')
        rvizAction.triggered.connect(self.rvizCall)

        # Create new action
        installZMQAction = QAction('&Update ZMQ', self)
        installZMQAction.triggered.connect(self.installZMQCall)

        # Create exit action
        enableNTPAction = QAction('&Enable Time Sync', self)
        enableNTPAction.triggered.connect(self.enableNTP)

        # Create exit action
        enableNetworkAction = QAction('&Enable Network', self)
        enableNetworkAction.triggered.connect(self.enableNetwork)

        # Create head tof camera action
        headCamTOFAction = QAction('&OpenHeadCam TOF', self)
        headCamTOFAction.triggered.connect(self.openHeadCamTOF)

         # Create ground tof camera action
        groundCamTOFAction = QAction('&OpenGroundCam TOF', self)
        groundCamTOFAction.triggered.connect(self.openGroundCamTOF)

         # Create head rgb  camera action
        headRGBAction = QAction('&OpenHeadRGB', self)
        headRGBAction.triggered.connect(self.openHeadRGB)

         #auto test mode action
        autoTestAction = QAction('&Auto Test', self)
        autoTestAction.triggered.connect(self.enableAutoTest)


        #Create force test mode action
        forceTestAction = QAction('&Force Test', self)
        forceTestAction.triggered.connect(self.enableForceTest)

        #Create resolution screen  action
        ResolutionScreenAction = QAction('&ResolutionScreen', self)
        ResolutionScreenAction.triggered.connect(self.ResolutionScreen)

        self.addAction(rvizAction)
        self.addAction(enableNetworkAction)
        self.addAction(enableNTPAction)
        self.addAction(installZMQAction)
        self.addAction(headCamTOFAction)
        self.addAction(groundCamTOFAction)
        self.addAction(headRGBAction)
        self.addAction(autoTestAction)
        self.addAction(forceTestAction)
        self.addAction(ResolutionScreenAction)
