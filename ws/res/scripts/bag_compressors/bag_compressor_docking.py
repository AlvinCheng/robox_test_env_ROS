#!/usr/bin/python

import sys
import getpass
import os
from os.path import isdir
from os.path import basename
import tarfile
import base64
import errno
import subprocess

NUM_ARGS = 1
USER = getpass.getuser()


class DockingBagCompressor:

  MAX_BAG_SIZE = 40000000
  MONITOR_DIR = "/home/{}/monitor_data".format(USER)
  BAG_SRC_FILE = "/home/{}/docking_recordings/docking_bag.bag".format(USER)
  BAG_ORIG_FILE = "/home/{}/docking_recordings/docking_bag.orig.bag".format(USER)
  OUTPUT_ZIP = "{}/bagToUpload_docking.tar.gz".format(MONITOR_DIR)
  OUTPUT_BASE64 = "{}/bagToUpload_docking.txt".format(MONITOR_DIR)

  def __init__(self):
    if not os.path.exists(os.path.dirname(self.MONITOR_DIR + "/")):
      try:
        os.makedirs(os.path.dirname(self.MONITOR_DIR + "/"))
      except OSError as exc:  # Guard against race condition
        if exc.errno != errno.EEXIST:
          print("---------------------------- PYTHON LOGS COMPRESSOR: COULD NOT MAKE THE DIRECTORY ---------------------------")

  def compress_bag(self):
    if os.path.exists(self.BAG_SRC_FILE):
      finalcmd = "rm {}; rosbag compress {}".format(self.BAG_ORIG_FILE, self.BAG_SRC_FILE)
      subprocess.Popen(finalcmd, shell=True).wait()
      with tarfile.open(self.OUTPUT_ZIP, "w:gz") as tar:
        tar.add(self.BAG_SRC_FILE, arcname=basename(self.BAG_SRC_FILE))
    else:
      print("Bag File Does Not Exist")
      sys.exit(1)

  def output_base64(self):
    with open(self.OUTPUT_ZIP, "rb") as f:
      data = f.read()
    encoded = base64.b64encode(data)

    with open(self.OUTPUT_BASE64, "wb") as output_file:
      output_file.write(encoded)

  def empty_output(self):
    print("Empty output section - pass")
    pass

  # with open(self.OUTPUT_BASE64, "w") as output_file:

  def get_dir_size(self, start_path):
    total_size = 0
    for dirpath, dirnames, filenames in os.walk(start_path):
      for f in filenames:
        fp = os.path.join(dirpath, f)
        total_size += os.path.getsize(fp)
    return total_size


def main():
  compressor = DockingBagCompressor()
  compressor.compress_bag()
  compressor.output_base64()


if __name__ == "__main__":
  main()
