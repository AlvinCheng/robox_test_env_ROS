#!/usr/bin/python

import sys
import getpass
import os
from os.path import isdir
from os.path import basename
import tarfile
import base64
import errno

USER = getpass.getuser()


class LogsCompressor:
  TYPE_HM = "hm"
  TYPE_ALL = "all"
  TYPE_SINGLE_FILE = "single_file"

  IDX_TYPE = 1
  IDX_FILE_PATH = 2

  MAX_LOGS_DIR_SIZE = 50 * 1024 * 1024  # 100 MB

  HOME_FOLDER = "/home/{}".format(USER)
  SRC_DIR_ALL = "/home/{}/logs".format(USER)
  SRC_DIR_HM = "{}/health_monitor".format(SRC_DIR_ALL)
  MONITOR_DIR = "/home/{}/monitor_data".format(USER)
  OUTPUT_ZIP = "{}/logs_compressed.tar.gz".format(MONITOR_DIR)
  OUTPUT_BASE64 = "{}/logs_encoded.txt".format(MONITOR_DIR)

  def __init__(self):
    if not os.path.exists(os.path.dirname(self.MONITOR_DIR + "/")):
      try:
        os.makedirs(os.path.dirname(self.MONITOR_DIR + "/"))
      except OSError as exc:  # Guard against race condition
        if exc.errno != errno.EEXIST:
          print("---------------------------- PYTHON LOGS COMPRESSOR: COULD NOT MAKE THE DIRECTORY ---------------------------")
    else:
      print("Apparently, it exists... :(")

  def compress_all(self):
    if isdir(self.SRC_DIR_ALL):
      with tarfile.open(self.OUTPUT_ZIP, "w:gz") as tar:
        tar.add(self.SRC_DIR_ALL, arcname=basename(self.SRC_DIR_ALL))

  def compress_latest(self):
    # only compress the latest 5 for each
    latest_logs_count = 5
    if isdir(self.SRC_DIR_ALL):
      with tarfile.open(self.OUTPUT_ZIP, "w:gz") as tar:
        for sub_item in os.listdir(self.SRC_DIR_ALL):
          sub_dir = os.path.join(self.SRC_DIR_ALL, sub_item)
          # print(sub_dir)
          if isdir(sub_dir):
            sync_csv_file = os.path.join(sub_dir, 'sync.csv')
            print(sync_csv_file)
            if os.path.isfile(sync_csv_file):
              with open(sync_csv_file, 'r') as f:
                filename_uuids = []
                for line in self.tail(f, latest_logs_count).split('\n'):
                  filename_uuids.append(line.split(',')[0])
                if filename_uuids:
                  print(filename_uuids)
                  if len(filename_uuids) < latest_logs_count:
                    filename_uuids.append('')
                  for item in os.listdir(sub_dir):
                    for filename_uuid in filename_uuids:
                      if filename_uuid in item or 'sync.csv' in item:
                        item_file = os.path.join(sub_dir, item)
                        print(item_file)
                        tar.add(item_file, item_file.replace(self.HOME_FOLDER, ''))
                        break

  def compress_hm(self):
    if isdir(self.SRC_DIR_HM):
      with tarfile.open(self.OUTPUT_ZIP, "w:gz") as tar:
        tar.add(self.SRC_DIR_HM, arcname=basename(self.SRC_DIR_HM))

  def compress_single_file(self, file_path):
    if os.path.exists(file_path):
      with tarfile.open(self.OUTPUT_ZIP, "w:gz") as tar:
        tar.add(file_path, arcname=basename(file_path))

  def output_base64(self):
    with open(self.OUTPUT_ZIP, "rb") as f:
      data = f.read()
    encoded = base64.b64encode(data)

    with open(self.OUTPUT_BASE64, "wb") as output_file:
      output_file.write(encoded)

  def empty_output(self):
    with open(self.OUTPUT_BASE64, "wb") as output_file:
      pass

  # return dir size in bytes
  def get_dir_size(self, start_path):
    total_size = 0
    for dirpath, dirnames, filenames in os.walk(start_path):
      for f in filenames:
        fp = os.path.join(dirpath, f)
        total_size += os.path.getsize(fp)
    return total_size

  def tail(self, f, lines=2):
    total_lines_wanted = lines

    BLOCK_SIZE = 1024
    f.seek(0, 2)
    block_end_byte = f.tell()
    lines_to_go = total_lines_wanted
    block_number = -1
    blocks = []  # blocks of size BLOCK_SIZE, in reverse order starting
    # from the end of the file
    while lines_to_go > 0 and block_end_byte > 0:
      if (block_end_byte - BLOCK_SIZE > 0):
        # read the last block we haven't yet read
        f.seek(block_number * BLOCK_SIZE, 2)
        blocks.append(f.read(BLOCK_SIZE))
      else:
        # file too small, start from begining
        f.seek(0, 0)
        # only read what was not read
        blocks.append(f.read(block_end_byte))
      lines_found = blocks[-1].count('\n')
      lines_to_go -= lines_found
      block_end_byte -= BLOCK_SIZE
      block_number -= 1
    all_read_text = ''.join(reversed(blocks))
    return '\n'.join(all_read_text.splitlines()[-total_lines_wanted:])


def main():
  try:
    os.rmdir(LogsCompressor.MONITOR_DIR)
  except OSError as e:
    print("Error: %s : %s" % (LogsCompressor.MONITOR_DIR, e.strerror))

  compressor = LogsCompressor()
  if sys.argv[LogsCompressor.IDX_TYPE] == LogsCompressor.TYPE_ALL:
    if compressor.get_dir_size(LogsCompressor.SRC_DIR_ALL) < LogsCompressor.MAX_LOGS_DIR_SIZE:
      print("Full logs size less than {}MB".format(LogsCompressor.MAX_LOGS_DIR_SIZE / 1024**2))
      compressor.compress_all()
      compressor.output_base64()
    else:
      # compress the last number indexes
      print("Full logs size more than {}MB".format(LogsCompressor.MAX_LOGS_DIR_SIZE / 1024**2))
      compressor.compress_latest()
      compressor.output_base64()
  elif sys.argv[LogsCompressor.IDX_TYPE] == LogsCompressor.TYPE_HM:
    print("Compressing HM logs")
    compressor.compress_hm()
    compressor.output_base64()
  elif sys.argv[LogsCompressor.IDX_TYPE] == LogsCompressor.TYPE_SINGLE_FILE:
    print("Get Single File: ", sys.argv[LogsCompressor.IDX_FILE_PATH])
    compressor.compress_single_file(sys.argv[LogsCompressor.IDX_FILE_PATH])
    compressor.output_base64()
  else:
    compressor.empty_output()


if __name__ == "__main__":
  main()
