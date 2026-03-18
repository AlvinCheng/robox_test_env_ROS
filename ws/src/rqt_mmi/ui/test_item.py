#!/bin/python
#encoding=utf-8

from python_qt_binding.QtWidgets import QPushButton
from python_qt_binding import loadUi
from python_qt_binding.QtCore import QAbstractListModel, QFile, QIODevice, Qt, Signal
from python_qt_binding.QtGui import QIcon, QImage, QPainter
from python_qt_binding.QtWidgets import QCompleter, QFileDialog, QGraphicsScene, QWidget, QPushButton, QMessageBox,QInputDialog
from python_qt_binding.QtSvg import QSvgGenerator
from python_qt_binding.QtCore import *
from python_qt_binding.QtGui import *
from python_qt_binding.QtWidgets import *
from utils import helpers, config, config
        
class QCustomQWidget(QWidget):
    def __init__ (self, parent = None):
        super(QCustomQWidget, self).__init__(parent)

        self.iconQLabel = QLabel()
        self.iconQLabel.setFixedHeight(47)

        self.textQLabel= QLabel()
        self.textQLabel.setObjectName("iconLable")

        self.versionQLabel= QLabel()
        self.versionQLabel.setFixedWidth(100)
        self.versionQLabel.setStyleSheet("QLabel{padding: 0px 0px -32px 0px;}")

        self.iconConnectionQLabel = QLabel()
        self.iconConnectionQLabel.setFixedWidth(30)
        self.iconConnectionQLabel.setFixedHeight(30)

        self.allQHBoxLayout  = QHBoxLayout()
        self.allQHBoxLayout.addWidget(self.iconQLabel, 0)
        self.allQHBoxLayout.addWidget(self.textQLabel, 1)
        self.allQHBoxLayout.addWidget(self.versionQLabel, 2)
        self.allQHBoxLayout.addWidget(self.iconConnectionQLabel, 3)

        self.setLayout(self.allQHBoxLayout)

    def setQLableText(self, text):
        self.textQLabel.setText(text)

    def setQLableVersion(self, text):
        font =QFont()
        font.setPointSize(7)
        self.versionQLabel.setFont(font)
        self.versionQLabel.setText(text)

    def setIcon (self, imagePath):
        self.iconQLabel.setPixmap(QPixmap(imagePath))
    def setConnectionIcon (self, imagePath):
        self.iconConnectionQLabel.setPixmap(QPixmap(imagePath))


class TestItem:
    def __init__(self, test_name, test_result):
        self.test_name = test_name
        self.test_result=test_result
        self._myQCustomQWidget = QCustomQWidget()

        self.connection_status = False
        self.version = ""

    def is_connected(self):
        return self.connection_status

    def update_status(self, connected, version):
        self.connection_status = connected
        self.version = version
        if connected:
            self._myQCustomQWidget.setConnectionIcon(config.TEST_RESULT_CONNECTED_ICON_PATH)
        else:
            self._myQCustomQWidget.setConnectionIcon(config.TEST_RESULT_DISCONNECTED_ICON_PATH)

        if self.test_name == config.LIDAR_SENSOR_NAME:
            self._myQCustomQWidget.setQLableVersion("  Lidar ver:{}".format(self.version))
        elif self.test_name == config.ATP_GCAM_BASIC_TEST or self.test_name == config.GROUND_CAM_FLOOR_CALIBRATION:
            self._myQCustomQWidget.setQLableVersion("  Gcam ver:{}".format(self.version))
        elif self.test_name == config.ATP_HCAM_BASIC_TEST or self.test_name == config.HEADCAM_SENSOR_NAME:
            self._myQCustomQWidget.setQLableVersion("  Hcam ver:{}".format(self.version))
        elif self.test_name == config.ATP_TILT_TEST:
            self._myQCustomQWidget.setQLableVersion("  Tilt ver:{}".format(self.version))
        elif self.test_name == config.ATP_MB_IMU_TEST:
            self._myQCustomQWidget.setQLableVersion("  MB ver:{}".format(self.version))
        elif self.test_name == config.ATP_MICROPHONE_TEST:
            self._myQCustomQWidget.setQLableVersion("  Head ver:{}".format(self.version))
        elif self.test_name == config.ATP_BOTTOM_RANGE_FINDERS:
            self._myQCustomQWidget.setQLableVersion("  st ver:{}".format(self.version))
        elif self.test_name == config.ATP_CLIFF_SNESOR_CALIBRATION:
            self._myQCustomQWidget.setQLableVersion("  board ver:{}".format(self.version))
            
