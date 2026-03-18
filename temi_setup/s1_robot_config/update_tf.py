#!/usr/bin/env python
# encoding: utf-8
import sys
import os
import cv2
import numpy as np
import math
import getpass
import copy
import time

USER = getpass.getuser()
FILE_PATH = "/home/{}/robot_config/camera_params.txt".format(USER)
TFFILE_PATH = "/home/{}/robot_config/tfConfig.txt".format(USER)
TFFILE_TMP_PATH = "/home/{}/robot_config/tfConfig_tmp.txt".format(USER)
CAMERATPYE_PATH = "/home/{}/robot_config/camera_type.txt".format(USER)
def calculateAngleDiffBetweenAxises(A,B,C,D):
    delta_pitch = math.asin(C / math.sqrt(math.pow(A, 2) + math.pow(C, 2)))
    delta_yaw = math.asin(B / math.sqrt(math.pow(A, 2) + math.pow(B, 2)))
    return delta_pitch, delta_yaw
def calculateAngle(A,B,C,D):
    roll = math.asin(B / math.sqrt(math.pow(B, 2) + math.pow(C, 2)))
    pitch = math.asin(A / math.sqrt(math.pow(A, 2) + math.pow(C, 2)))
    yaw = math.asin(B / math.sqrt(math.pow(A, 2) + math.pow(B, 2)))
    return roll, pitch, yaw
def createPoseMat(x,y,z,roll,pitch,yaw):
    matrix = np.zeros((4,4))
    matrix[0, 0] = math.cos(yaw) * math.cos(pitch)
    matrix[0, 1] = math.cos(yaw) * math.sin(pitch) * math.sin(roll) - math.sin(yaw) * math.cos(roll)
    matrix[0, 2] = math.cos(yaw) * math.sin(pitch) * math.cos(roll) + math.sin(yaw) * math.sin(roll)
    matrix[0, 3] = x
    matrix[1, 0] = math.sin(yaw) * math.cos(pitch)
    matrix[1, 1] = math.sin(yaw) * math.sin(pitch) * math.sin(roll) + math.cos(yaw) * math.cos(roll)
    matrix[1, 2] = math.sin(yaw) * math.sin(pitch) * math.cos(roll) - math.cos(yaw) * math.sin(roll)
    matrix[1, 3] = y
    matrix[2, 0] = -math.sin(pitch)
    matrix[2, 1] = math.cos(pitch) * math.sin(roll)
    matrix[2, 2] = math.cos(pitch) * math.cos(roll)
    matrix[2, 3] = z
    matrix[3, 3] = 1.0
    return matrix

def fromBase2Cam(point,matrix):
    point_matrix = np.zeros((4,1))
    point_matrix[0] = point[0]
    point_matrix[1] = point[1]
    point_matrix[2] = point[2]
    point_matrix[3] = 1.0
    point_matrix_inv = np.dot(matrix, point_matrix)
    point_cam = np.mat([point_matrix_inv[0], point_matrix_inv[1], point_matrix_inv[2]])
    return point_cam

def createIntrinsics(fx,fy,cx,cy):
    matrix = np.zeros((3,3))
    matrix[0, 0] = fx
    matrix[1, 1] = fy
    matrix[0, 2] = cx
    matrix[1, 2] = cy
    matrix[2, 2] = 1.0
    return matrix

def pointFromRGB2Depth(point,pixel_2_camera_rgb,pixel_2_camera_depth):
    point_pixel = np.dot(pixel_2_camera_rgb, point)
    point_new = np.dot(np.linalg.inv(pixel_2_camera_depth), point_pixel)
    return point_new

def calPlane(pointA,pointB,pointC):
    normalA = pointA - pointB
    normalB = pointB - pointC
    normal_vector = [normalA[1] * normalB[2] - normalA[2] * normalB[1],
                        normalA[2] * normalB[0] - normalA[0] * normalB[2],
                        normalA[0] * normalB[1] - normalA[1] * normalB[0]]
    normal_vector = normal_vector / np.linalg.norm(normal_vector)

    A = normal_vector[0]
    B = normal_vector[1]
    C = normal_vector[2]
    D = -(A * pointA[0] + B * pointA[1] + C * pointA[2])
    return A,B,C,D

def updateHead():
    HEAD_ONI_WIDTH = 320
    HEAD_ONI_HEIGHT = 200
    HEAD_RESOLUTION_X = 640
    HEAD_RESOLUTION_Y = 400

    old_fdx = head_rgb_fx * HEAD_ONI_WIDTH / HEAD_RESOLUTION_X
    old_fdy = head_rgb_fy * HEAD_ONI_HEIGHT / HEAD_RESOLUTION_Y
    old_u0 = head_rgb_u0 * HEAD_ONI_WIDTH / HEAD_RESOLUTION_X
    old_v0 = head_rgb_v0 * HEAD_ONI_HEIGHT / HEAD_RESOLUTION_Y
    new_fdx = head_depth_fx * HEAD_ONI_WIDTH / HEAD_RESOLUTION_X
    new_fdy = head_depth_fy * HEAD_ONI_HEIGHT / HEAD_RESOLUTION_Y
    new_u0 = head_depth_u0 * HEAD_ONI_WIDTH / HEAD_RESOLUTION_X
    new_v0 = head_depth_v0 * HEAD_ONI_HEIGHT / HEAD_RESOLUTION_Y

    pointA = [100.0, 100.0, 100.0]
    pointB = [100.0, 200.0, 200.0]
    pointC = [100.0, 200.0, 100.0]

    pose_matrix = createPoseMat(tilt_depth_cam_x, tilt_depth_cam_y, tilt_depth_cam_z, tilt_depth_cam_roll, tilt_depth_cam_pitch, tilt_depth_cam_yaw)
    pose_matrix_inv = np.linalg.inv(pose_matrix)
    # 转到相机坐标系下
    pointA_cam_old = fromBase2Cam(pointA, pose_matrix_inv)
    temp_point = copy.deepcopy(pointA_cam_old)
    pointA_cam_old[0] = -temp_point[1]
    pointA_cam_old[1] = -temp_point[2]
    pointA_cam_old[2] = temp_point[0]
    pointB_cam_old = fromBase2Cam(pointB, pose_matrix_inv)
    temp_point = copy.deepcopy(pointB_cam_old)
    pointB_cam_old[0] = -temp_point[1]
    pointB_cam_old[1] = -temp_point[2]
    pointB_cam_old[2] = temp_point[0]
    pointC_cam_old = fromBase2Cam(pointC, pose_matrix_inv)
    temp_point = copy.deepcopy(pointC_cam_old)
    pointC_cam_old[0] = -temp_point[1]
    pointC_cam_old[1] = -temp_point[2]
    pointC_cam_old[2] = temp_point[0]

    # 三点求平面
    A,B,C,D = calPlane(pointA_cam_old, pointB_cam_old, pointC_cam_old)

    ROLL, PITCH, YAW = calculateAngle(A, B, C, D)
    # 计算新的roll
    pixel_2_camera_rgb = createIntrinsics(old_fdx, old_fdy, old_u0, old_v0)

    pixel_2_camera_depth= createIntrinsics(new_fdx, new_fdy, new_u0, new_v0)

    pointA_new = pointFromRGB2Depth(pointA_cam_old,pixel_2_camera_rgb,pixel_2_camera_depth)
    pointB_new = pointFromRGB2Depth(pointB_cam_old,pixel_2_camera_rgb,pixel_2_camera_depth)
    pointC_new = pointFromRGB2Depth(pointC_cam_old,pixel_2_camera_rgb,pixel_2_camera_depth)

    A_new,B_new,C_new,D_new = calPlane(pointA_new, pointB_new, pointC_new)

    ROLL_new, PITCH_new, YAW_new = calculateAngle(A_new, B_new, C_new, D_new)
    ROLL_diff = ROLL_new - ROLL
    PITCH_diff = PITCH_new - PITCH
    YAW_diff = YAW_new - YAW

    tilt_depth_cam_roll_new = tilt_depth_cam_roll
    tilt_depth_cam_pitch_new = tilt_depth_cam_pitch + PITCH_diff
    tilt_depth_cam_yaw_new = tilt_depth_cam_yaw + ROLL_diff

    pose_matrix_new = createPoseMat(tilt_depth_cam_x, tilt_depth_cam_y, tilt_depth_cam_z, tilt_depth_cam_roll_new, tilt_depth_cam_pitch_new, tilt_depth_cam_yaw_new)

    pointA_baseline_new = fromBase2Cam(pointA_new, pose_matrix_new)
    pointB_baseline_new = fromBase2Cam(pointB_new, pose_matrix_new)
    pointC_baseline_new = fromBase2Cam(pointC_new, pose_matrix_new)

    tilt_depth_cam_pitch_new=("%.4f"%tilt_depth_cam_pitch_new)
    tilt_depth_cam_yaw_new=("%.4f"%tilt_depth_cam_yaw_new)
    print('tilt_depth_cam_pitch_new: ', tilt_depth_cam_pitch_new)
    print('tilt_depth_cam_yaw_new: ', tilt_depth_cam_yaw_new)
    with open(TFFILE_PATH) as f1,open(TFFILE_TMP_PATH,'w') as f2:
        lines = f1.readlines()
        for line in lines:
            pos = line.find('=')
            pos_end = line.find(';')
            tmpKey = line[0:pos]
            if tmpKey == 'tilt_depth_cam_pitch':
                f2.write('tilt_depth_cam_pitch=' + str(tilt_depth_cam_pitch_new) + 'f;\n')
            elif tmpKey == 'tilt_depth_cam_yaw':
                f2.write('tilt_depth_cam_yaw=' + str(tilt_depth_cam_yaw_new) + 'f;\n')    
            else:
                f2.write(line)
    os.remove(TFFILE_PATH)
    os.rename(TFFILE_TMP_PATH, TFFILE_PATH)

def updateGround():
    GROUND_ONI_WIDTH = 160
    GROUND_ONI_HEIGHT = 100
    GROUND_RESOLUTION_X = 640
    GROUND_RESOLUTION_Y = 400
    GROUND_RGB_RESOLUTION_X = 640
    GROUND_RGB_RESOLUTION_Y = 480
    GROUND_RGB_WIDTH = 160
    GROUND_RGB_HEIGHT = 120

    old_fdx = ground_rgb_fx * GROUND_RGB_WIDTH / GROUND_RGB_RESOLUTION_X
    old_fdy = ground_rgb_fy * GROUND_RGB_HEIGHT / GROUND_RGB_RESOLUTION_Y
    old_u0 = ground_rgb_u0 * GROUND_RGB_WIDTH / GROUND_RGB_RESOLUTION_X
    old_v0 = ground_rgb_v0 * GROUND_RGB_HEIGHT / GROUND_RGB_RESOLUTION_Y
    new_fdx = ground_depth_fx * GROUND_ONI_WIDTH / GROUND_RESOLUTION_X
    new_fdy = ground_depth_fy * GROUND_ONI_HEIGHT / GROUND_RESOLUTION_Y
    new_u0 = ground_depth_u0 * GROUND_ONI_WIDTH / GROUND_RESOLUTION_X
    new_v0 = ground_depth_v0 * GROUND_ONI_HEIGHT / GROUND_RESOLUTION_Y

    pointA = [100.0, 100.0, 0.0]
    pointB = [100.0, 200.0, 0.0]
    pointC = [200.0, 100.0, 0.0]

    pose_matrix = createPoseMat(base_groundCam_x, base_groundCam_y, base_groundCam_z,base_groundCam_roll, base_groundCam_pitch, base_groundCam_yaw)
    pose_matrix_inv = np.linalg.inv(pose_matrix)
    # 转到相机坐标系下
    pointA_cam_old = fromBase2Cam(pointA, pose_matrix_inv)
    pointB_cam_old = fromBase2Cam(pointB, pose_matrix_inv)
    pointC_cam_old = fromBase2Cam(pointC, pose_matrix_inv)

    # 三点求平面 平面方程 Ax + By + Cz + D = 0
    A,B,C,D = calPlane(pointA_cam_old, pointB_cam_old, pointC_cam_old)
    old_roll, old_pitch, old_yaw = calculateAngle(A, B, C, D)

    # print("old_roll:", old_roll)
    # print("old_pitch:", old_pitch)
    # 计算新的roll
    pixel_2_camera_rgb = createIntrinsics(old_fdx, old_fdy, old_u0, old_v0)

    pixel_2_camera_depth= createIntrinsics(new_fdx, new_fdy, new_u0, new_v0)

    pointA_new = pointFromRGB2Depth(pointA_cam_old,pixel_2_camera_rgb,pixel_2_camera_depth)
    pointB_new = pointFromRGB2Depth(pointB_cam_old,pixel_2_camera_rgb,pixel_2_camera_depth)
    pointC_new = pointFromRGB2Depth(pointC_cam_old,pixel_2_camera_rgb,pixel_2_camera_depth)

    A_new,B_new,C_new,D_new = calPlane(pointA_new, pointB_new, pointC_new)
    new_roll, new_pitch, new_yaw = calculateAngle(A_new, B_new, C_new, D_new)

    # print("new_roll:", new_roll)
    # print("new_pitch:", new_pitch)
    roll_diff = new_roll - old_roll
    pitch_diff = new_pitch - old_pitch
    # print("roll_diff:", roll_diff)
    # print("pitch_diff:", pitch_diff)
    base_groundCam_yaw_new = base_groundCam_yaw
    base_groundCam_pitch_new = np.abs(base_groundCam_pitch + pitch_diff)
    base_groundCam_roll_new = base_groundCam_roll + roll_diff

    pose_matrix_new = createPoseMat(base_groundCam_x, base_groundCam_y, base_groundCam_z,base_groundCam_roll_new, base_groundCam_pitch_new, base_groundCam_yaw_new)

    pointA_baseline_new = fromBase2Cam(pointA_new, pose_matrix_new)
    pointB_baseline_new = fromBase2Cam(pointB_new, pose_matrix_new)
    pointC_baseline_new = fromBase2Cam(pointC_new, pose_matrix_new)

    A_baseline,B_baseline,C_baseline,D_baseline = calPlane(pointA_baseline_new, pointB_baseline_new, pointC_baseline_new)
    base_groundCam_z_new = float(base_groundCam_z - D_baseline)

    base_groundCam_z_new=("%.4f"%base_groundCam_z_new)
    base_groundCam_pitch_new=("%.4f"%base_groundCam_pitch_new)
    base_groundCam_roll_new=("%.4f"%base_groundCam_roll_new)
    print('base_groundCam_z_new: ', base_groundCam_z_new)
    print('base_groundCam_pitch_new: ', base_groundCam_pitch_new)
    print('base_groundCam_roll_new: ', base_groundCam_roll_new)
    with open(TFFILE_PATH) as f1,open(TFFILE_TMP_PATH,'w') as f2:
        lines = f1.readlines()
        for line in lines:
            pos = line.find('=')
            pos_end = line.find(';')
            tmpKey = line[0:pos]
            if tmpKey == 'base_groundCam_z':
                f2.write('base_groundCam_z=' + str(base_groundCam_z_new) + 'f;\n')
            elif tmpKey == 'base_groundCam_pitch':
                f2.write('base_groundCam_pitch=' + str(base_groundCam_pitch_new) + 'f;\n')
            elif tmpKey == 'base_groundCam_roll':
                f2.write('base_groundCam_roll=' + str(base_groundCam_roll_new) + 'f;\n')
            else:
                f2.write(line)
    os.remove(TFFILE_PATH)
    os.rename(TFFILE_TMP_PATH, TFFILE_PATH)

with open(CAMERATPYE_PATH) as f:
    if ('ground_camera,ORBBEC_CAMERA' in line for line in f):
        if os.path.exists(FILE_PATH) == 0:
            command = "source /home/ninetripod/workspace/Robox/ROS/ws/devel/setup.bash;taskset -c 0,1,2 rosrun camera_drv_lib camera_driver_test g 0 0 0"
            os.system(command)
            with open(TFFILE_PATH) as f:
                lines = f.readlines()
                for line in lines:
                    pos = line.find('=')
                    pos_end = line.find('f')
                    tmpKey = line[0:pos]
                    if "base_groundCam_roll" == tmpKey:
                        base_groundCam_roll = float(line[pos+1:pos_end])
                    elif "base_groundCam_pitch" == tmpKey:
                        base_groundCam_pitch = float(line[pos+1:pos_end])
                    elif "base_groundCam_yaw" == tmpKey:
                        base_groundCam_yaw = float(line[pos+1:pos_end])
                    elif "base_groundCam_x" == tmpKey:
                        base_groundCam_x = float(line[pos+1:pos_end])
                    elif "base_groundCam_y" == tmpKey:
                        base_groundCam_y = float(line[pos+1:pos_end])
                    elif "base_groundCam_z" == tmpKey:
                        base_groundCam_z = float(line[pos+1:pos_end])
            with open(FILE_PATH) as f:
                lines = f.readlines()
                for line in lines:
                    pos = line.find('=')
                    pos_end = line.find(';')
                    tmpKey = line[0:pos]
                    if "ground_depth_fx" == tmpKey:
                        ground_depth_fx = float(line[pos+1:pos_end])
                    elif "ground_depth_fy" == tmpKey:
                        ground_depth_fy = float(line[pos+1:pos_end])
                    elif "ground_depth_u0" == tmpKey:
                        ground_depth_u0 = float(line[pos+1:pos_end])
                    elif "ground_depth_v0" == tmpKey:
                        ground_depth_v0 = float(line[pos+1:pos_end])
                    elif "ground_rgb_fx" == tmpKey:
                        ground_rgb_fx = float(line[pos+1:pos_end])
                    elif "ground_rgb_fy" == tmpKey:
                        ground_rgb_fy = float(line[pos+1:pos_end])
                    elif "ground_rgb_u0" == tmpKey:
                        ground_rgb_u0 = float(line[pos+1:pos_end])
                    elif "ground_rgb_v0" == tmpKey:
                        ground_rgb_v0 = float(line[pos+1:pos_end])
            updateGround()







