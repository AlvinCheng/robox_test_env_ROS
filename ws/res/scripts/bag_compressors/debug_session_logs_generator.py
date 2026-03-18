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


class DebugSessionLogsGenerator:
  TYPE_NO_SLAM = "no_slam"
  TYPE_ONLY_SLAM = "only_slam"
  TYPE_ALL = "all"
  IDX_TYPE = 1

  MAX_LOGS_DIR_SIZE = 100 * 1024 * 1024  # 20 MB

  HOME_FOLDER = "/home/{}".format(USER)
  OUTPUT_ZIP = "{}/debug_logs.tar.gz".format(HOME_FOLDER)

  DOCKING_BAG_FILE = "/home/{}/docking_recordings/docking_bag_last_failed.bag".format(USER)
  DEPTH_BAG_FILE = "/home/{}/depth_recordings/depth_bag.bag".format(USER)
  GROUND_BAG_FILE = "/home/{}/ground_recordings/ground_bag.bag".format(USER)
  DEBUG_BAG_FILE = "/home/{}/debug_recordings/debug_bag.bag".format(USER)

  SLAM_MAP_FILE = "/home/{}/slam_state.pbstream".format(USER)
  NAV_MAP_FILE = "/home/{}/mapping_state.pbstream".format(USER)

  LOGS_DIR_ALL = "/home/{}/logs".format(USER)

  AUDIO_MIC_RECORDS_FILE = "/tmp/raw_mic_mixed.wav".format(USER)
  AUDIO_SPK_RECORDS_FILE = "/tmp/raw_spk_mixed.wav".format(USER)

  SLAM_RECORDS_FOLDER = "/home/{}/slam_recordings".format(USER)

  # SLAM_RECORDS_MAPPING = "/home/{}/slam_recordings_mapping".format(USER)
  # SLAM_RECORDS_CONTINUE_MAPPING = "/home/{}/slam_recordings_continue_mapping".format(USER)
  # SLAM_RECORDS_LOCALIZATION = "/home/{}/slam_recordings_localization".format(USER)

  def __init__(self):
    print("Apparently, it exists... :(")

  def compress_debug_session_logs(self, export_type):
    got_logs = False
    with tarfile.open(self.OUTPUT_ZIP, "w:gz") as tar:
      if export_type != DebugSessionLogsGenerator.TYPE_ONLY_SLAM:
        # // 1. depth bag
        print("1. Get depth bag")
        if os.path.exists(self.DEPTH_BAG_FILE):
          tar.add(self.DEPTH_BAG_FILE, self.DEPTH_BAG_FILE.replace(self.HOME_FOLDER, ''))
        # // 2. ground bag
        print("2. Get ground bag")
        if os.path.exists(self.GROUND_BAG_FILE):
          tar.add(self.GROUND_BAG_FILE, self.GROUND_BAG_FILE.replace(self.HOME_FOLDER, ''))
        # // 3. maps
        print("3. Get map files")
        if os.path.exists(self.SLAM_MAP_FILE) and os.path.exists(self.NAV_MAP_FILE):
          tar.add(self.SLAM_MAP_FILE, self.SLAM_MAP_FILE.replace(self.HOME_FOLDER, ''))
          tar.add(self.NAV_MAP_FILE, self.NAV_MAP_FILE.replace(self.HOME_FOLDER, ''))
        # // 4. json file of map elements
        print("4. Get json file of map elements.(not implemented)")

        # // 5. debug recorder bag file
        print("5. Get debug recorder bag file")
        if os.path.exists(self.DEBUG_BAG_FILE):
          tar.add(self.DEBUG_BAG_FILE, self.DEBUG_BAG_FILE.replace(self.HOME_FOLDER, ''))
        # // 6. logs file
        print("6. Get logs file")
        if isdir(self.LOGS_DIR_ALL):
          got_logs = True
          if self.get_dir_size(DebugSessionLogsGenerator.LOGS_DIR_ALL) < DebugSessionLogsGenerator.MAX_LOGS_DIR_SIZE:
            print("Full logs size less than {}MB".format(DebugSessionLogsGenerator.MAX_LOGS_DIR_SIZE / 1024**2))
            self.add_all_logs(tar)
          else:
            # compress the last two indexes
            print("Full logs size more than {}MB".format(DebugSessionLogsGenerator.MAX_LOGS_DIR_SIZE / 1024**2))
            self.add_latest_logs(tar)
        # // 7. audio recordings
        print("7. Get audio recordings")
        if os.path.exists(self.AUDIO_MIC_RECORDS_FILE):
          tar.add(self.AUDIO_MIC_RECORDS_FILE, self.AUDIO_MIC_RECORDS_FILE.replace('/tmp', ''))
        if os.path.exists(self.AUDIO_SPK_RECORDS_FILE):
          tar.add(self.AUDIO_SPK_RECORDS_FILE, self.AUDIO_SPK_RECORDS_FILE.replace('/tmp', ''))

      if export_type != DebugSessionLogsGenerator.TYPE_NO_SLAM:
        # // 8. including slam?
        print("8. Get slam recordings")
        if os.path.exists(self.SLAM_RECORDS_FOLDER):
          tar.add(self.SLAM_RECORDS_FOLDER, self.SLAM_RECORDS_FOLDER.replace(self.HOME_FOLDER, ''))
        if not got_logs:
          self.add_latest_logs(tar)
        # if os.path.exists(self.SLAM_RECORDS_MAPPING):
        #     tar.add(self.SLAM_RECORDS_MAPPING, self.SLAM_RECORDS_MAPPING.replace(self.HOME_FOLDER, ''))
        # if os.path.exists(self.SLAM_RECORDS_CONTINUE_MAPPING):
        #     tar.add(self.SLAM_RECORDS_CONTINUE_MAPPING, self.SLAM_RECORDS_CONTINUE_MAPPING.replace(self.HOME_FOLDER, ''))
        # if os.path.exists(self.SLAM_RECORDS_LOCALIZATION):
        #     tar.add(self.SLAM_RECORDS_LOCALIZATION, self.SLAM_RECORDS_LOCALIZATION.replace(self.HOME_FOLDER, ''))

  def add_all_logs(self, tar):
    tar.add(self.LOGS_DIR_ALL, arcname=basename(self.LOGS_DIR_ALL))

  def add_latest_logs(self, tar):
    for sub_item in os.listdir(self.LOGS_DIR_ALL):
      sub_dir = os.path.join(self.LOGS_DIR_ALL, sub_item)
      # print sub_dir
      if isdir(sub_dir):
        sync_csv_file = os.path.join(sub_dir, 'sync.csv')
        print(sync_csv_file)
        if os.path.isfile(sync_csv_file):
          with open(sync_csv_file, 'r') as f:
            filename_uuids = []
            for line in self.tail(f, 10).split('\n'):
              filename_uuids.append(line.split(',')[0])
            if filename_uuids:
              print(filename_uuids)
              if len(filename_uuids) < 10:
                filename_uuids.append('')
              for item in os.listdir(sub_dir):
                for filename_uuid in filename_uuids:
                  if filename_uuid in item or 'sync.csv' in item:
                    item_file = os.path.join(sub_dir, item)
                    print(item_file)
                    tar.add(item_file, item_file.replace(self.HOME_FOLDER, ''))
                    break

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
  compressor = DebugSessionLogsGenerator()
  if len(sys.argv) == NUM_ARGS + 1:
    if sys.argv[DebugSessionLogsGenerator.IDX_TYPE] == DebugSessionLogsGenerator.TYPE_ALL:
      compressor.compress_debug_session_logs(sys.argv[DebugSessionLogsGenerator.IDX_TYPE])
    elif sys.argv[DebugSessionLogsGenerator.IDX_TYPE] == DebugSessionLogsGenerator.TYPE_NO_SLAM:
      compressor.compress_debug_session_logs(sys.argv[DebugSessionLogsGenerator.IDX_TYPE])
    elif sys.argv[DebugSessionLogsGenerator.IDX_TYPE] == DebugSessionLogsGenerator.TYPE_ONLY_SLAM:
      compressor.compress_debug_session_logs(sys.argv[DebugSessionLogsGenerator.IDX_TYPE])
    else:
      print("Wrong arguments")


if __name__ == "__main__":
  main()
