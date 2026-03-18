#!/usr/bin/env python
from python_qt_binding.QtCore import QThread
import subprocess
import config
import os
import helpers
# what do we check here?

class RvizHelpers(QThread):
    def __init__(self):
        QThread.__init__(self)

    def run(self):
        #helpers.run_script(os.path.join(config.ROOT_DIR, 'scripts', 'robox_rviz.sh;'))
        command = "source /home/ninetripod/workspace/Robox/ROS/ws/devel/setup.bash;sh scripts/robox_rviz.sh;sleep 300000"
        terminal = ['xterm', '-e', 'cd {}; {}'.format(config.ROOT_DIR, command)]
        subprocess.Popen(terminal, stdout=subprocess.PIPE, stderr=subprocess.PIPE, stdin=subprocess.PIPE) 
		
               
              
