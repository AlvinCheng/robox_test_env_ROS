#!/usr/bin/env python

import os
import sys
import uuid
import socket
import subprocess
import ConfigParser
import string
import time
import zipfile
import binascii
import codecs
import sqlite3
import ctypes
import struct
import ftplib
import errno
import re
import json
import random
import pdb

reload(sys)
sys.setdefaultencoding('utf-8')

# Stacic variables
MY_ERROR = "FAILED:"
MY_OK = "ALL PASS:"

# Global variables
fout = None
mps_topdir = None
Nvmgr_Path = "nvmemgr"
SCAN_PATH = None
VERSION = "00.00.002"

# Log levels
LOG_DEBUG = 1
LOG_INFO = 2
LOG_WARN = 3
LOG_ERR = 4
LOG_LEVEL = LOG_INFO

def is_linux_os():
    if len(sys.platform) >= 5 and sys.platform[:5] == 'linux':
        return True
    return False


def get_os_type():
    if len(sys.platform) >= 5 and sys.platform[:5] == 'linux':
        return "linux"
    else:
        return "windows"


# Color controls
import color
from color import bcolors
if not is_linux_os():
    Color = color.WinColor()


# Return color based on log level
def get_log_color(level):
    if level == LOG_DEBUG or level == LOG_INFO:
        return ''
    if level == LOG_WARN:
        return bcolors.YELLOW
    if level == LOG_ERR:
        return bcolors.RED
    return bcolors.RED


def get_log_prefix(level):
    if level == LOG_DEBUG:
        return 'dbg : '
    if level == LOG_INFO:
        return 'info: '
    if level == LOG_WARN:
        return 'warn: '
    if level == LOG_ERR:
        return 'err : '
    return 'err : '


def do_fd_log(fd, level, msg, stdout=0, newline=1, color=None):
    if stdout and color is None:
        color = get_log_color(level)

    if color is None:
        color = ''

    prefix = ''
    if not stdout:
        prefix = get_log_prefix(level)

    if is_linux_os():
        if stdout:
            fd.write(color + prefix + time.strftime('%Y-%m-%d %H:%M:%S ', time.localtime()) + msg + bcolors.ENDC)
        else:
            fd.write(prefix + time.strftime('%Y-%m-%d %H:%M:%S ', time.localtime()) + msg)

        if newline:
            fd.write(os.linesep)
            
        fd.flush()
    else:
        reset_color = 0
        if stdout:
            reset_color = 1
            if color == bcolors.YELLOW:
                Color.set_yellow_text()
            elif color == bcolors.RED:
                Color.set_red_text()
            elif color == bcolors.GREEN:
                Color.set_green_text()
            else:
                reset_color = 0
                Color.reset_color()

        fd.write(prefix + time.strftime('%Y-%m-%d %H:%M:%S ', time.localtime()) + msg)

        if newline:
            fd.write(os.linesep)
            
        fd.flush()

        if reset_color:
            Color.reset_color()


class io_global():
    def __init__(self, Fd, logFile):
        global fout
        self.fd = Fd
        self.logfile = logFile + '.log'
        self.logFd = open(self.logfile, 'wb')
        fout = self
        INFO("io_global Open log file: {0}".format(self.logfile))

    def __del__(self):
        if self.logFd:
            self.logFd.close()

    def append(self, line):
        if self.logFd:
            self.logFd.write(line)
            self.logFd.write(os.linesep)
            self.logFd.flush()
        self.fd.write(line)
        self.fd.write(os.linesep)
        self.fd.flush()

    def read(self, file):
        while True:
            line = file.readline()
            if not line:
                break
            if self.logFd:
                self.logFd.write(line)
                self.logFd.flush()
            self.fd.write(line)
            self.fd.flush()

    def readbuf(self, buf):
        self.do_log(LOG_INFO, buf)

    def do_log(self, level, buf, color=None):
        do_fd_log(self.logFd, level, buf, stdout=0, newline=1, color=color)

        if level >= LOG_LEVEL and self.logFd:
            do_fd_log(self.fd, level, buf, stdout=1, newline=1, color=color)

    def readbuforiginal(self, buf):
        do_fd_log(self.fd, LOG_INFO, buf, stdout=1, newline=0)
        if self.logFd:
            do_fd_log(self.logFd, LOG_INFO, buf, stdout=0, newline=0)

    def close(self):
        if self.logFd:
            self.logFd.close()
        return self.logfile

    def rename(self, newname):
        newname = newname + ".log"
        name = self.logfile
        mode = self.logFd.mode.lower()
        posn = self.logFd.tell()
        self.logFd.close()
        os.rename(name, newname)
        self.logfile = newname
        newmode = mode
        if "w" in mode:
            newmode = "r+"
            if "b" in mode:
                newmode += "b"
        self.logFd = open(newname, newmode)
        self.logFd.seek(posn)

        INFO("io_global Rename log file: {0} -> {1}".format(name, newname))
        return self


def __do_log_internal(level, msg, color=None):
    if fout is None:
        do_fd_log(sys.stdout, level, msg, stdout=1, color=color)
    else:
        fout.do_log(level, msg, color)


def DEBUG(msg):
    __do_log_internal(LOG_DEBUG, msg)


def INFO(msg):
    __do_log_internal(LOG_INFO, msg)


def WARN(msg):
    __do_log_internal(LOG_WARN, msg)


def ERR(msg):
    __do_log_internal(LOG_ERR, msg)


def log_color(level, msg, color):
    __do_log_internal(level, msg, color)


def str_to_u32(Str):
    return binascii.b2a_hex(Str)


def u32_to_str(Str):
    return binascii.a2b_hex(Str)


def u32list_to_str(ulist):
    strs = ''
    for i in ulist:
        uvalue = hex(string.atoi(i, 16))
        if cmp(uvalue, '0x0') != 0:
            str_value = u32_to_str(uvalue[2:])
            strs = strs + str_value[::-1]
    return strs


def str_to_u32list(Str):
    i = 0
    str_len = len(Str)
    u32list = []
    while i < str_len:
        if i + 3 < str_len:
            str4 = Str[i:i + 4]
            u32str = str(str_to_u32(str4[::-1]))
        else:
            str4 = Str[i:str_len]
            u32str = str(str_to_u32(str4[::-1]))
            u32str = '0' * 2 * (i + 4 - str_len) + u32str
        i = i + 4
        u32list.append('0x' + u32str)
    return u32list


def prepare_commands(*args):
    command = ''
    if len(args) < 1:
        return command
    else:
        for i in args:
            command += str(i)
        command = '0x' + command
    return command


def get_my_ip():
    try:
        csock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        csock.connect(('8.8.8.8', 80))
        (addr, port) = csock.getsockname()
        csock.close()
        return addr
    except socket.error:
        return "127.0.0.1"


def get_host_name():
    try:
        HostName = socket.gethostname()
        return HostName
    except socket.error:
        return "localhost"


def get_mac_address():
    try:
        node = uuid.getnode()
        mac = uuid.UUID(int=node).hex[-12:]
        return mac
    except:
        return "Error, can not get mac address"

    
def getConfig(confile, section, *arg):
    if len(arg) < 1:
        return "Error"
    cf = ConfigParser.ConfigParser()
    cf.read(confile)
    ret = []
    for i in arg:
        value = cf.get(section, i)
        ret.append(value)
    return ret


