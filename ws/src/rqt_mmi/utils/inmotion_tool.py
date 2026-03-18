import os
import inspect

import subprocess
import config


INMOTION_CAMERA_ID_HEAD = 1
INMOTION_CAMERA_ID_GROUND = 2

INMOTION_CAMERA_FUNCTION_STATUS = 1
INMOTION_CAMERA_FUNCTION_DISTANCE = 2
INMOTION_CAMERA_FUNCTION_CALIBRATION =3
def run_inmotion_tool(camera_id, function_id):
    prefix_camera = ''
    if camera_id == INMOTION_CAMERA_ID_HEAD:
        prefix_camera = '-h'
    elif camera_id == INMOTION_CAMERA_ID_GROUND:
        prefix_camera = '-g'
    else:
        print('Wrong camera id: {}'.format(camera_id))
        return
    
    prefix_function = ''
    if function_id == INMOTION_CAMERA_FUNCTION_STATUS:
        prefix_function = '-s'
    elif function_id == INMOTION_CAMERA_FUNCTION_DISTANCE:
        prefix_function = '-d'
    elif function_id == INMOTION_CAMERA_FUNCTION_CALIBRATION:
        prefix_function = '-c'
    else:
        print('Wrong function id: {}'.format(function_id))

    full_cmd = '{} {} {}'.format(config.INMOTION_TOOL_FILE_PATH, prefix_camera, prefix_function)

    print(full_cmd)

    # let's go
    # os.system(full_cmd)
    p = subprocess.Popen(full_cmd, shell=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    return p



