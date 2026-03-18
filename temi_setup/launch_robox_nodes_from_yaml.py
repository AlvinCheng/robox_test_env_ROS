#!/bin/env python
import yaml
import sys
import subprocess
import time
import os
from os.path import expanduser

def main():
  if(len(sys.argv) != 2):
    print("Usage: python {} <nodes config file>".format(__file__))
    return
  
  nodes_config_file = sys.argv[1]
  FNULL = open(os.devnull, 'w')
  with open(nodes_config_file, "r") as f:
    configs = yaml.safe_load(f)
    for node in configs['robox_nodes']:
      if node['enabled']:
        cmds = node['start_cmd'].split()
        # special handling for path
        if node['name'] in ['cartographer', 'navigation_map']:
          for idx, cmd in enumerate(cmds):
            if "~" in cmd:
              cmds[idx] = cmd.replace("~", expanduser("~"))
        subprocess.Popen(cmds, stdout=FNULL, stderr=subprocess.STDOUT)
        time.sleep(node['wait_time'])
        print("Started: {}, cmds: {}, wait time: {}\n".format(node['name'], cmds, node['wait_time']))


if __name__ == "__main__":
  main()