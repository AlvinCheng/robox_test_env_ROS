import os
import subprocess
import threading
import rclpy
from rclpy.node import Node
from tf2_ros.static_transform_broadcaster import StaticTransformBroadcaster
import math

from geometry_msgs.msg import TransformStamped

import config
from geometry_msgs.msg import PolygonStamped, Point32
from visualization_msgs.msg import Marker
from visualization_msgs.msg import MarkerArray
from std_msgs.msg import Header
from geometry_msgs.msg import Point
from math import sin, cos, pi
import yaml

dic_of_frames = {
    "base_laser": ["/base_link", "/laser"],
    "base_groundCam": ["/base_link", "/ground_camera_link"],
    "base_wheel": ["/center_of_rotation_link", "/base_link"],
    "tilt_rgb_cam": ["/tilt", "/head_rgb_frame"],
    "base_range_right": ["/base_link", "/rangefinder0"],
    "base_range_left": ["/base_link", "/rangefinder1"],
    "base_range_middle": ["/base_link", "/rangefinder2"],
    "base_back_range_right": ["/base_link", "/back_rangefinder0"],
    "base_back_range_left": ["/base_link", "/back_rangefinder1"],
    "base_back_range_middle": ["/base_link", "/back_rangefinder2"],
    "tilt_depth_cam": ["/tilt", "/head_depth_frame"],
}


class TemiFootPrint(object):

  def __init__(self):
    home = os.path.expanduser("~")
    robot_params_file = os.path.join(home, "robot_config/robot_model.yaml")
    with open(robot_params_file, 'r') as f:
      configs = yaml.safe_load(f)
      robot_model_name = configs['robot_model']['name']

      header = Header()
      header.frame_id = "center_of_rotation_link"

      self.foot_print_msg = PolygonStamped()
      self.foot_print_msg.header = header

      # build foot_print_msg
      if robot_model_name == "Temi":
        side_dist = configs['robot_model']['side_dist']
        front_dist = configs['robot_model']['front_dist']
        back_dist = configs['robot_model']['back_dist']
        wheel_to_base_dist = configs['robot_model']['wheel_to_base_dist']
        # left front corner
        self.foot_print_msg.polygon.points.append(Point32(x=front_dist, y=side_dist))
        # left back corner
        rect_back = back_dist + wheel_to_base_dist
        self.foot_print_msg.polygon.points.append(Point32(x=-rect_back, y=side_dist))

        for i in range(50):
          theta = i / 50.0 * pi + pi / 2
          x = side_dist * cos(theta) - rect_back
          y = side_dist * sin(theta)
          self.foot_print_msg.polygon.points.append(Point32(x=x, y=y))
        # right back corner
        self.foot_print_msg.polygon.points.append(Point32(x=-rect_back, y=-side_dist))
        # right front corner
        self.foot_print_msg.polygon.points.append(Point32(x=front_dist, y=-side_dist))
      elif robot_model_name == "Platform":
        robot_radius = configs['robot_model']['side_dist']
        for i in range(50):
          theta = i / 50.0 * 2 * pi
          x = robot_radius * cos(theta)
          y = robot_radius * sin(theta)
          self.foot_print_msg.polygon.points.append(Point32(x=x, y=y))
        pass
      else:
        print("Unknown robot model: %s" % robot_model_name)
        return

    # build dead zone markers
    robot_params_file = os.path.join(home, "robot_config/local_obs_map.yaml")
    with open(robot_params_file, 'r') as f:
      configs = yaml.safe_load(f)
      deadzone_angles = configs['laser']['deadzone_angles']

      self.lidar_deadzone_msg = MarkerArray()
      length = 5
      index = 1  # start from 1
      for angle in deadzone_angles:
        marker = Marker()
        marker.id = index
        marker.header.frame_id = "laser"
        marker.type = Marker.LINE_STRIP
        marker.ns = "lidar dead zone"
        marker.action = Marker.ADD
        # marker scale
        marker.scale.x = 0.005
        marker.scale.y = 0.0
        marker.scale.z = 0.0

        # marker color
        marker.color.a = 1.0
        marker.color.r = 1.0
        marker.color.g = 0.0
        marker.color.b = 0.0

        # marker orientaiton
        marker.pose.orientation.x = 0.0
        marker.pose.orientation.y = 0.0
        marker.pose.orientation.z = 0.0
        marker.pose.orientation.w = 1.0

        # marker position
        marker.pose.position.x = 0.0
        marker.pose.position.y = 0.0
        marker.pose.position.z = 0.0

        # marker line points
        marker.points = []
        # first point
        start_point = Point()
        start_point.x = 0.0
        start_point.y = 0.0
        start_point.z = 0.0
        marker.points.append(start_point)
        # second point
        end_point = Point()
        end_point.x = length * cos(angle)
        end_point.y = length * sin(angle)
        end_point.z = 0.0
        marker.points.append(end_point)
        self.lidar_deadzone_msg.markers.append(marker)
        index += 1


class StaticPublisher(Node):

  def __init__(self):
    super().__init__('static_publisher')

    self.foot_print_object = TemiFootPrint()

    self.foot_print_publisher = self.create_publisher(PolygonStamped, "/temi_footprint", 10)
    self.lidar_deadzone_publisher = self.create_publisher(MarkerArray, "/lidar_dead_zone", 10)

    timer_period = 0.1  # seconds
    self.timer = self.create_timer(timer_period, self.timer_callback)

    self._tf_publisher = StaticTransformBroadcaster(self)
    self.create_all_static_transforms()

  def quaternion_from_euler(self, roll, pitch, yaw):
    """
        Converts euler roll, pitch, yaw to quaternion (w in last place)
        quat = [x, y, z, w]
        Bellow should be replaced when porting for ROS 2 Python tf_conversions is done.
        """
    cy = math.cos(yaw * 0.5)
    sy = math.sin(yaw * 0.5)
    cp = math.cos(pitch * 0.5)
    sp = math.sin(pitch * 0.5)
    cr = math.cos(roll * 0.5)
    sr = math.sin(roll * 0.5)

    q = [0] * 4
    q[0] = cy * cp * sr - sy * sp * cr
    q[1] = sy * cp * sr + cy * sp * cr
    q[2] = sy * cp * cr - cy * sp * sr
    q[3] = cy * cp * cr + sy * sp * sr

    return q

  def create_all_static_transforms(self):
    with open(config.ROBOT_CONFIG_FILE, 'r') as f:
      data = f.readlines()

    dict_of_frames = {}
    for line in data:
      if line.strip() == '':
        continue
      full_line = line.strip().split('=')
      splited_names = full_line[0].split('_')
      trans_name = '_'.join(splited_names[:-1])
      trans_key = splited_names[-1]
      trans_value = float(full_line[1].replace("f", "").replace(";", ""))
      if trans_key not in ['x', 'y', 'z', 'yaw', 'pitch', 'roll']:
        print("Error trans_key found: {}".format(trans_key))
      else:
        if trans_name not in dict_of_frames:
          # print("Added new key {}".format(trans_name))
          dict_of_frames[trans_name] = {"x": 0.0, "y": 0.0, "z": 0.0, "roll": 0.0, "pitch": 0.0, "yaw": 0.0}
        dict_of_frames[trans_name][trans_key] = trans_value

    list_of_static_tfs = []
    for trans_name, trans_value in dict_of_frames.items():
      if trans_name in dic_of_frames:
        # tf_publisher = StaticTransformBroadcaster(self)
        static_transformStamped = TransformStamped()
        static_transformStamped.header.stamp = self.get_clock().now().to_msg()
        static_transformStamped.header.frame_id = dic_of_frames[trans_name][0]
        static_transformStamped.child_frame_id = dic_of_frames[trans_name][1]
        static_transformStamped.transform.translation.x = trans_value["x"]
        static_transformStamped.transform.translation.y = trans_value["y"]
        static_transformStamped.transform.translation.z = trans_value["z"]
        quat = self.quaternion_from_euler(trans_value["roll"], trans_value["pitch"], trans_value["yaw"])
        static_transformStamped.transform.rotation.x = quat[0]
        static_transformStamped.transform.rotation.y = quat[1]
        static_transformStamped.transform.rotation.z = quat[2]
        static_transformStamped.transform.rotation.w = quat[3]
        # print()
        list_of_static_tfs.append(static_transformStamped)
    self._tf_publisher.sendTransform(list_of_static_tfs)

  def timer_callback(self):
    # self.foot_print_object.foot_print_msg.header.stamp = self.get_clock().now().to_msg()
    self.foot_print_publisher.publish(self.foot_print_object.foot_print_msg)
    self.lidar_deadzone_publisher.publish(self.foot_print_object.lidar_deadzone_msg)


def main(args=None):
  rclpy.init(args=args)
  static_publisher = StaticPublisher()

  rclpy.spin(static_publisher)

  # Destroy the node explicitly
  # (optional - otherwise it will be done automatically
  # when the garbage collector destroys the node object)
  static_publisher.destroy_node()
  rclpy.shutdown()


if __name__ == "__main__":
  main()
