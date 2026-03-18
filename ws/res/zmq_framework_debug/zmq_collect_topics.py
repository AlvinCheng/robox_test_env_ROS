# !/usr/bin/env python
import os
import re

home = os.path.expanduser("~")
defines_path = os.path.join(home, "workspace", "Robox", "ROS", "ws", "res", "generic_lib", "defines_topics.h")
answer = ""
if os.path.isfile(defines_path):
  with open(defines_path, 'r') as d:
    for line in d:
      if "#define " in line:
        if not line.startswith("//"):
          new_line = re.search('"(.*)"', line)
          if new_line:
            new_line = new_line.group(1)
            answer += " " + new_line

answer += ' /tf'
print(answer)
