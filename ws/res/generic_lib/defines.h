/*
 * defines.h
 *
 */

#pragma once

#include <boost/format.hpp>

#include "defines_commands.h"
#include "defines_errors.h"
#include "defines_parameters.h"
#include "defines_resources.h"
#include "defines_topics.h"
#include "generic_helpers.h"
#include "pass_generator.h"

// Debuging mode for all nodes - undef for realtime mode
#define ROBOX_DEBUG_MODE

// Debug Mode Per Node
#define FOLLOWER_DEBUG_MODE
#define RM_DEBUG_MODE
#define GROUND_DEBUG_MODE
#define DEPTH_DEBUG_MODE
#define PBLED_DEBUG_MODE
#define MOTHERBOARD_DEBUG_MODE
#define TILT_DEBUG_MODE
#define LIDAR_DEBUG_MODE
#define DOCKING_DEBUG_MODE
#define LOCAL_OBS_DEBUG_MODE
#define COMMAND_PARSER_DEBUG_MODE

#ifndef ROBOX_DEBUG_MODE
#undef FOLLOWER_DEBUG_MODE
#undef RM_DEBUG_MODE
#undef GROUND_DEBUG_MODE
#undef DEPTH_DEBUG_MODE
#undef PBLED_DEBUG_MODE
#undef MOTHERBOARD_DEBUG_MODE
#undef TILT_DEBUG_MODE
#undef LIDAR_DEBUG_MODE
// #undef DOCKING_DEBUG_MODE  // docking debug mode on by default
#undef LOCAL_OBS_DEBUG_MODE
#undef COMMAND_PARSER_DEBUG_MODE
#endif

// Node Num
enum NodeNum {
  N_HEALTH_MONITOR = 0,
  N_MONITOR_WD,
  N_MOTHERBOARD,
  N_LIDAR,
  N_TILT,
  N_COMMAND_PARSER,
  N_DEPTH_TRACK,
  N_ROBOT_MANAGER,
  N_SLAM,
  N_NAVIGATION_MAP,
  N_DYNAMIC_TRACKING,
  N_LOCAL_OBS_MAP,
  N_GROUND_CAMERA,
  N_DOCKING,
  N_TOF_BOTTOM,
  N_PBLED,
  N_RELOCATION,
  N_CHARGER_BOARD,

  // these two nodes are not really handled by HM
  N_JOY_NODE,
  N_GENERIC_LIB  // this is only used to create events
};

// Nodes

#define ALL_NODES "All Nodes"

// Frames
#define LASER_FRAME ("laser")
#define MAP_FRAME ("map")
#define BASE_LINK_FRAME ("base_link")
#define LOCAL_MAP_FRAME ("local_map")
#define LOCAL_NAV_FRAME ("local_nav_frame")
#define GROUND_CAMERA_LINK_FRAME ("ground_camera_link")
#define WHEEL_FRAME ("center_of_rotation_link")
#define ODOM_FRAME ("odom")
#define TILT_FRAME ("tilt")
#define FRONT_RIGHT_PROXIMITY_FRAME ("rangefinder0")
#define FRONT_LEFT_PROXIMITY_FRAME ("rangefinder1")
#define FRONT_CENTER_PROXIMITY_FRAME ("rangefinder2")
#define BACK_RIGHT_PROXIMITY_FRAME ("back_rangefinder0")
#define BACK_LEFT_PROXIMITY_FRAME ("back_rangefinder1")
#define BACK_CENTER_PROXIMITY_FRAME ("back_rangefinder2")
#define HEAD_DEPTH_FRAME ("head_depth_frame")
#define HEAD_RGB_FRAME ("head_rgb_frame")
#define PROJECTED_DEPTH_FRAME ("projected_head_camera_link")

// protocal defines here
#define LOCALHOST "tcp://0.0.0.0:"
#define ZMQ_SERVICE_PORT_START_NUM 10000
#define ZMQ_PORT_START_NUM 11000
#define FIRST_CHAR_OF_TOPIC '/'
// ZMQ_SYSCOMMANDS_PORTS
#define ZMQ_PORT_ZMQ_DEBUG_SYSCOMMAND_ADDR LOCALHOST "11300"
#define ZMQ_PORT_SYSCOMMAND_START_PORT (11301)
// ZMQ_HEALTH_MONITOR_PORTS
#define ZMQ_PORT_HM_START_PORT (11400)
// keep a safety range here, according to the number of nodes
#define ZMQ_PORT_HM_KA_START_PORT (11500)

// multi publishers topics
#define ZMQ_PORT_COMMANG_MSG_DEBUG LOCALHOST "11600"
#define ZMQ_PORT_COMMAND_MSG_PARSER LOCALHOST "11601"
#define ZMQ_PORT_COMMAND_MSG_XBOX LOCALHOST "11602"

#define ZMQ_PORT_TILT_CLOSED_LOOP_DEPTH LOCALHOST "11605"
#define ZMQ_PORT_TILT_CLOSED_LOOP_XBOX LOCALHOST "11606"
#define ZMQ_PORT_TILT_CLOSED_LOOP_DEBUG LOCALHOST "11607"

#define ZMQ_PORT_TILT_SET_ANGLE_PARSER LOCALHOST "11610"
#define ZMQ_PORT_TILT_SET_ANGLE_DEPTH LOCALHOST "11611"
#define ZMQ_PORT_TILT_SET_ANGLE_DEBUG LOCALHOST "11612"

#define ZMQ_PORT_HEAD_TOF_ON_OFF_DEPTH_HEADCAM LOCALHOST "11615"
#define ZMQ_PORT_HEAD_TOF_ON_OFF_DEPTH_PARSER LOCALHOST "11616"

#define ZMQ_PORT_TILT_TILT_EQUALIZER_DEBUG LOCALHOST "11620"

// transformations
#define TF_PORT_MAP_ODOM LOCALHOST "11900"
#define TF_PORT_BASE_LINK_TILT LOCALHOST "11901"
#define TF_PORT_LOCAL_MAP_TRANSFORM LOCALHOST "11902"
#define TF_PORT_ODOM_WHEEL LOCALHOST "11903"
#define TF_PORT_CUTTED_MAP_TRANSFORM LOCALHOST "11904"

// print colors

#define RED_BOLD_INT(val) (boost::format("\033[1;31m%d\033[0m") % val)
#define RED_BOLD_STR(val) (boost::format("\033[1;31m%s\033[0m") % val)
#define GREEN_BOLD_INT(val) (boost::format("\033[1;32m%d\033[0m") % val)
#define GREEN_BOLD_STR(val) (boost::format("\033[1;32m%s\033[0m") % val)
#define YELLOW_BOLD_INT(val) (boost::format("\033[1;33m%d\033[0m") % val)
#define YELLOW_BOLD_STR(val) (boost::format("\033[1;33m%s\033[0m") % val)
#define BLUE_BOLD_INT(val) (boost::format("\033[1;34m%d\033[0m") % val)
#define BLUE_BOLD_STR(val) (boost::format("\033[1;34m%s\033[0m") % val)
#define MAGENTA_BOLD_INT(val) (boost::format("\033[1;35m%d\033[0m") % val)
#define MAGENTA_BOLD_STR(val) (boost::format("\033[1;35m%s\033[0m") % val)
#define CYAN_BOLD_INT(val) (boost::format("\033[1;36m%d\033[0m") % val)
#define CYAN_BOLD_STR(val) (boost::format("\033[1;36m%s\033[0m") % val)
#define WHITE_BOLD_INT(val) (boost::format("\033[1;37m%d\033[0m") % val)
#define WHITE_BOLD_STR(val) (boost::format("\033[1;37m%s\033[0m") % val)

// functions and constants
#define DEG2RADD(x) ((x)*0.01745329251994329575)
#define RAD2DEGG(x) ((x)*57.29577951308232087721)
#define M_PI 3.14159265358979323846   /* pi   */
#define D_2_PI 6.28318530717958647692 /* 2*pi */
#define D_5DEGRES_IN_RADIANS 0.08727
#define D_30DEGRES_IN_RADIANS 0.523599  /* 30 [degrees]*/
#define D_100DEGRES_IN_RADIANS 1.74533  // 100 [degree] in radians

/*
Colors:
0: Red
32: Orange
64: Yellow
96: Green
128: Aqua
160: Blue
192: Purple
224: Pink
 */

// ground + local
enum PointState {
  OBSTACLE = 0,  // Red
  BURN = 20,
  SUSPECT_OBS = 44,
  INVALID = 66,
  HASH_CLEAR = 95,  // Added by Anders for special handling of hash clear
  CLEAR = 96,       // Green
  FLOOR_EDGE = 130,
  LOW_POINT = 159,
  HIGHT_POINT = 161,
  SLOPE_UP = 200,
  SLOPE_DOWN = 220,
  ABYSS = 255,  // Pink
};

enum rmToDepthCommand { INIT_BY_BUTTON = 0, INIT_BY_VOICE = 1, SNAP_TO_USER_DEPTH = 2, STOP_DEPTH = 3, MOVE_TILT = 4 };

#define ORBBEC_CAMERA_TYPE 0
#define INMOTION_CAMERA_TYPE 1
#define GROUND_CAMERA "ground_camera"
#define HEAD_CAMERA "head_camera"
