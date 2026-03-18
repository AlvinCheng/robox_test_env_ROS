#!/usr/bin/python

import sys
import getpass
import os
from os.path import isdir
from os.path import basename
import tarfile
import base64
import errno

NUM_ARGS = 1
USER = getpass.getuser()


class HeyTemiRecordingsCompressor:

  MAX_BAG_SIZE = 40000000
  MONITOR_DIR = "/home/{}/monitor_data".format(USER)
  SRC_FILE = "/tmp/hey_temi_record"
  OUTPUT_ZIP = "{}/hey_temi_recordings.tar.gz".format(MONITOR_DIR)
  OUTPUT_BASE64 = "{}/hey_temi_recordings.txt".format(MONITOR_DIR)

  def __init__(self):
    if not os.path.exists(os.path.dirname(self.MONITOR_DIR + "/")):
      try:
        os.makedirs(os.path.dirname(self.MONITOR_DIR + "/"))
      except OSError as exc:  # Guard against race condition
        if exc.errno != errno.EEXIST:
          print("---------------------------- PYTHON HeyTemiCompressor COMPRESSOR: COULD NOT MAKE THE DIRECTORY ---------------------------")

  def compress_folder(self):
    if os.path.exists(self.SRC_FILE):
      with tarfile.open(self.OUTPUT_ZIP, "w:gz") as tar:
        tar.add(self.SRC_FILE, arcname=basename(self.SRC_FILE))
    else:
      print("Hey Temi Recording Not Exist")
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
  compressor = HeyTemiRecordingsCompressor()
  compressor.compress_folder()
  compressor.output_base64()


if __name__ == "__main__":
  main()
