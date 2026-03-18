#!/usr/bin/env python
import sys
import threading
import time
from io import BytesIO
import os

import time
import rospy

from tf2_ros import TransformBroadcaster
import zmq
from geometry_msgs.msg import PoseStamped
from geometry_msgs.msg import PointStamped
from geometry_msgs.msg import PoseWithCovarianceStamped

import config
import importlib


class RvizServer():

  def __init__(self, robot_address):
    rospy.init_node('zmq_rviz_server', anonymous=True)

    self.robot_address = robot_address
    if config.ROBOT_PRE_TCP in robot_address:
      self.robot_ip = robot_address.replace(config.ROBOT_PRE_TCP, "")
    elif config.ROBOT_PRE_UDP in robot_address:
      self.robot_ip = robot_address.replace(config.ROBOT_PRE_UDP, "")
    else:
      self.robot_ip = robot_address

  def send_to_robot_goal(self, msg):
    s2 = BytesIO()
    msg.serialize(s2)
    # print(msg)
    d2 = s2.getvalue()
    self.zmq_goal_publisher.send(d2, group=str(self.goal_port))

  def send_to_robot_clicked_point(self, msg):
    s2 = BytesIO()
    msg.serialize(s2)
    # print(msg)
    d2 = s2.getvalue()
    self.zmq_clicked_point_publisher.send(d2, group=str(self.clicked_port))

  def send_to_robot_initial_pose(self, msg):
    s2 = BytesIO()
    msg.serialize(s2)
    # print(msg)
    d2 = s2.getvalue()
    self.zmq_initial_pose_publisher.send(d2, group=str(self.pose_port))

  def set_rviz_subscribers(self):
    context = zmq.Context.instance()

    self.zmq_goal_publisher = context.socket(zmq.PUB)
    self.goal_port = 11995
    self.zmq_goal_publisher.connect("tcp://{}:{}".format(self.robot_ip, self.goal_port))
    rospy.Subscriber("/move_base_simple/goal", PoseStamped, self.send_to_robot_goal)
    rospy.Subscriber("/goal_pose", PoseStamped, self.send_to_robot_goal)

    self.zmq_clicked_point_publisher = context.socket(zmq.RADIO)
    self.clicked_port = 11996
    self.zmq_clicked_point_publisher.connect("udp://{}:{}".format(self.robot_ip, self.clicked_port))
    rospy.Subscriber("/clicked_point", PointStamped, self.send_to_robot_clicked_point)

    self.zmq_initial_pose_publisher = context.socket(zmq.PUB)
    self.pose_port = 11997
    self.zmq_initial_pose_publisher.connect("tcp://{}:{}".format(self.robot_ip, self.pose_port))
    rospy.Subscriber("/initialpose", PoseWithCovarianceStamped, self.send_to_robot_initial_pose)

  def get_topic_port(self, topic_name):
    import os
    HOME_FOLDER = os.path.expanduser("~")
    line_number = 0
    port_start = 0
    current_path = os.path.dirname(os.path.realpath(__file__))
    parent_path = os.path.abspath(os.path.join(current_path, os.pardir))
    define_topics_file_path = os.path.join(parent_path, "generic_lib", "defines_topics.h")
    defines_file_path = os.path.join(parent_path, "generic_lib", "defines.h")

    with open(define_topics_file_path, 'r') as f:
      lines = f.readlines()
      for line in lines:
        line_number += 1
        if "#define" in line:
          if "/" in line:
            import re
            found = re.findall(r'"(.*?)"', line)
            if found:
              found = found[0]
              if topic_name == found:
                break

      with open(defines_file_path, 'r') as p:
        lines = p.readlines()
        for line in lines:
          if "#define ZMQ_PORT_START_NUM " in line:
            for l in line.split():
              if l.isdigit():
                port_start = int(l)
                break
            break

    return str(port_start + line_number)

  def normalize_msgtype(self, name):
    """Normalize message typename.

    Args:
        name: Message typename.

    Returns:
        Normalized name.

    """
    if isinstance(name, str):
        parent_name = os.path.basename(os.path.dirname(name))
        if parent_name != 'msg':
            name = os.path.join(os.path.dirname(name), 'msg', os.path.basename(name))
        return name

  def zmq_receiver_thread(self, port, msgtype1_str, rviz_topic):
    socket_a = self.robot_address + ":" + str(port)
    print("Start topic: {}, socket_a: {}".format(rviz_topic, socket_a))
    subscriber_connected = False
    if config.ROBOT_PRE_TCP in socket_a:
      context = zmq.Context()
      subscriber = context.socket(zmq.SUB)
      try:
        subscriber.setsockopt_string(zmq.SUBSCRIBE, '')
      except TypeError:
        subscriber.setsockopt(zmq.SUBSCRIBE, b'')
      try:
        subscriber.setsockopt(zmq.LINGER, 0)
        subscriber.setsockopt(zmq.CONFLATE, 1)  # to make the subscription only handle last message
        subscriber.connect(socket_a)
        subscriber_connected = True
      except Exception as e:
        print(e)
        print(rviz_topic, " Didn't connect TCP.")
    else:
      context = zmq.Context.instance()
      try:
        subscriber = context.socket(zmq.DISH)
        subscriber.setsockopt(zmq.CONFLATE, 1)
      except AttributeError:
        print("Your version of python-zmq is not updated.\n" \
            "Please run the following script (with sudo):\n" \
            "sudo sh {} \n".format(config.ZMQ_PYTHON_UPDATE_SCRIPT))
      try:
        subscriber.bind(socket_a)
        subscriber.join(str(port))
        subscriber_connected = True
      except Exception:
        print(rviz_topic, " Didn't connect UDP.")
    if not subscriber_connected:
      return
    msgtype_str = self.normalize_msgtype(msgtype1_str)
    module_name = '.'.join(msgtype_str.split('/')[:-1])
    class_name = msgtype_str.split('/')[-1]
    msg_class = getattr(importlib.import_module(module_name), class_name)
    is_tf_topic = False
    if rviz_topic == "/tf":
      is_tf_topic = True
      ros_publisher = TransformBroadcaster()
    else:
      ros_publisher = rospy.Publisher(rviz_topic, msg_class, queue_size=10)

    while True:
      if not is_tf_topic and ros_publisher.get_num_connections() < 1:
        if subscriber_connected:
          print("No one is listening to: {}, disconnect it".format(rviz_topic))
          subscriber.disconnect(socket_a)
          subscriber_connected = False
        else:
          # print("Waiting for subscribers to connet: ", rviz_topic)
          time.sleep(1)
        continue
      else:
        if not subscriber_connected:
          print("Reconnecting to {} - {}".format(rviz_topic, socket_a))
          subscriber.connect(socket_a)
          subscriber_connected = True
        else:
          pass
      try:
        data = subscriber.recv(copy=True)
        message_object = msg_class()
        try:
          message_object.deserialize(data)
        except Exception as e:
          print("Error deserializing message: ", e)

        if hasattr(message_object, 'header'):
          if message_object.header.frame_id == "":
            # print("Message dropped: {}".format(message_object))
            continue
          message_object.header.stamp = rospy.Time.now()

        if is_tf_topic:
          ros_publisher.sendTransform(message_object)
        else:
          ros_publisher.publish(message_object)
        
        # print("{} {}".format(rviz_topic, sys.getsizeof(data)))
      except KeyboardInterrupt:
        print("DONE!")
        exit(0)

  def create_remote_connections(self):
    with open(config.TOPIC_TO_RVIZ_FILE_PATH, 'r') as f:
      rviz_topic_list = [rviz.strip("\n") for rviz in f.readlines()]

    with open(config.TOPIC_TO_MSG_FILE_PATH, 'r') as f:
      topics_msgs_line = {topic_msg.split("=")[0].strip("\n"): topic_msg.split("=")[1].strip("\n") for topic_msg in f.readlines()}

    # signal.signal(signal.SIGINT, self.signal_handler)

    for rviz_topic in rviz_topic_list:
      if "#" not in rviz_topic:
        if rviz_topic == "/tf":
          for port in config.list_of_tf_topics:
            msgtype1_str = topics_msgs_line[rviz_topic]
            processThread = threading.Thread(target=self.zmq_receiver_thread, args=(port, msgtype1_str, rviz_topic))
            processThread.start()
        else:
          port = self.get_topic_port(rviz_topic)
          if rviz_topic not in topics_msgs_line:
            continue
          msgtype1_str = topics_msgs_line[rviz_topic]
          processThread = threading.Thread(target=self.zmq_receiver_thread, args=(port, msgtype1_str, rviz_topic))
          processThread.start()
        continue

  def run(self):
    self.create_remote_connections()
    self.set_rviz_subscribers()


if __name__ == "__main__":
  if len(sys.argv) < 2:
    print("No robot number was entered! Please be focused!")
    sys.exit(0)
  else:
    rviz_server = RvizServer(sys.argv[1])
    rviz_server.run()
