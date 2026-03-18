#!/usr/bin/env python
import sys
import threading
from io import BytesIO
from genpy import message, DeserializationError

import rosgraph
import roslib

import zmq
from rospy.msg import deserialize_messages
from rostopic import ROSTopicException, _resource_name_package
from zmq import Again

import time

import zmq.ssh

import config

SPECIAL_NODES = {
    "/robotNodesStatus": "ZMQ_PORT_HM_START_PORT",
    "/syscommand": "ZMQ_PORT_SYSCOMMAND_START_PORT",
    "/Tilt/closed_loop_speed": "TILT_CLOSED_LOOP",
    "/Head/tof_camera_on_off": "ZMQ_PORT_HEAD_TOF_ON_OFF_DEPTH",
    "/command": "COMMAND_MSG",
    "/tf": "TF",
    "/keepalive": "ZMQ_PORT_HM_KA_START_PORT",
    "/Tilt/set_angle": "TILT_SET_ANGLE"
}
NODES_NUM = 17
stop = False
once = False


def get_post_list(param, port=None):
  import os
  import re
  HOME_FOLDER = os.path.expanduser("~")
  port_list = []
  current_path = os.path.dirname(os.path.realpath(__file__))
  parent_path = os.path.abspath(os.path.join(current_path, os.pardir))
  file_path = os.path.join(parent_path, "generic_lib", "defines.h")

  # special case if it's syscommand or keepalive or robotNodesStatus
  if param in ["ZMQ_PORT_SYSCOMMAND_START_PORT", "ZMQ_PORT_HM_KA_START_PORT", "ZMQ_PORT_HM_START_PORT"]:
    with open(file_path, "r") as f:
      lines = f.readlines()
      for line in lines:
        if param in line:
          start_port = int(re.search(r'\d+', line).group())
          for item in range(start_port, start_port + NODES_NUM):
            port_list.append("tcp://127.0.0.1:{}".format(item))
          return port_list
    return []
  with open(file_path, 'r') as f:
    lines = f.readlines()
    for line in lines:
      if param in line:
        new_line = re.search('"(.*)"', line)
        if new_line:
          new_line = new_line.group(1)
          if port:
            if new_line == port:
              return [port]
          else:
            try:
              int(new_line)
            except ValueError as e:
              continue
            port_list.append(new_line)
  print("param: {}. {}".format(param, port_list))
  return port_list


def main(argv):
  global once, stop
  hz = False
  try:
    if len(argv) > 1:
      for w in ["hz", "HZ", "--hz", "--HZ", "-hz"]:
        if w in argv:
          hz = True
          argv.remove(w)
          break
      if "-1" in argv:
        once = True
        argv.remove("-1")
    if len(argv) == 1:
      if argv[0] in list(SPECIAL_NODES.keys()):
        t_list = []
        for port in get_post_list(SPECIAL_NODES[argv[0]]):
          if not port.startswith("//"):
            port = port.replace("tcp://127.0.0.1:", "")
            t = threading.Thread(target=run, args=(argv, hz, port))
            t.start()
            t_list.append(t)
            time.sleep(0.1)
        t = threading.Thread(target=run, args=(argv, hz))
        time.sleep(0.1)
        t_list.append(t)
        t.start()
        for t in t_list:
          t.join()

      else:
        run(argv, hz)
    else:
      print("Wrong arguments")
  except KeyboardInterrupt:
    stop = True


def wait_and_go(subscriber, hz, ssh, port, msg_class, topic_name):
  global once, stop
  if hz:
    print("Printing topic msg time differences...\n")
  else:
    if not ssh:
      print("Listening to topic: {} on port: {}\n".format(topic_name[0], port))
  last_time = time.time()

  try:
    while not stop:
      # s = subscriber.recv_multipart()
      # print "waiting: {}".format(port)

      s = subscriber.recv()

      start = time.time()
      if hz:
        t = time.time()
        print("Time from last: {}\nHz: {}\n\n".format(t - last_time, 1.0 / (t - last_time)))
      else:
        if ssh:
          return s, port, start
        msg = msg_class()
        l = []
        sio = BytesIO()
        sio1 = BytesIO()
        sio.write(s)
        sio1.write(s)
        try:
          deserialize_messages(sio, l, msg_class)

        except DeserializationError:
          l = []
        try:
          msg.deserialize(sio1.getvalue())
        except DeserializationError:
          msg = msg_class()

        if len(l) > 0:
          if sys.getsizeof(l[0]) > sys.getsizeof(msg):
            if l:
              for msg_list in l:
                print(str(msg_list) + "\n")
              else:
                "no ser"
          else:
            if ssh:
              return msg, port
            else:
              print(str(msg) + "\n")
        else:
          if ssh:
            return msg, port
          else:
            print(str(msg) + "\n")
      last_time = start
      if once:
        stop = True
        break
    subscriber.close()
  except KeyboardInterrupt as key:
    print("Close socket")
    subscriber.close()


def run(topic_name, hz=False, port=None, ssh=None):
  context = zmq.Context()

  if port is None:
    port = get_topic_port(topic_name[0])

  else:
    port = int(port)

  if ssh:
    port = int(port) - config.PORT_ADDED
  socket_a = "tcp://localhost:"

  subscriber = context.socket(zmq.SUB)
  try:
    subscriber.setsockopt_string(zmq.SUBSCRIBE, '')
  except TypeError:
    subscriber.setsockopt(zmq.SUBSCRIBE, b'')

  try:
    subscriber.connect(socket_a + str(port))
  except Exception:
    print(port)

  topic_type = None
  with open(config.TOPIC_TO_MSG_FILE_PATH, 'r') as f:
    for line in f.readlines():
      line = line.strip("\n")
      if topic_name[0] == line.split("=")[0]:
        topic_type = line.split("=")[1]
        break
  if not topic_type:
    print("Topic {} not found in {}".format(topic_name[0], config.TOPIC_TO_MSG_FILE_PATH))
    return
  else:
    print("Topic type: {}".format(topic_type))
  if " " in topic_type:
    topic_type = topic_type.replace(" ", "")
  msg_class = roslib.message.get_message_class(topic_type)
  if msg_class is None:
    print("Wrong topic name")
    return
  else:
    print("Msg Class: {}".format(msg_class))
  if ssh:
    return subscriber, hz, ssh, port, msg_class, topic_name
  else:
    wait_and_go(subscriber, hz, ssh, port, msg_class, topic_name)


def get_topic_port(topic_name):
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


def get_msg_class(topic_name, topic_type):
  topic_name = rosgraph.names.script_resolve_name('rostopic', topic_name)
  try:
    msg_class = roslib.message.get_message_class(topic_type)
  except:
    raise ROSTopicException("invalid topic type: %s" % topic_type)
  if msg_class is None:
    pkg = _resource_name_package(topic_type)
    raise ROSTopicException("invalid message type: %s.\nIf this is a valid message type, perhaps you need to type 'rosmake %s'" % (topic_type, pkg))
  # disable /rosout and /rostime as this causes blips in the pubsub network due to rostopic pub often exiting quickly
  # rospy.init_node('rostopic', anonymous=True, disable_rosout=True, disable_rostime=True)
  # pub = rospy.Publisher(topic_name, msg_class, latch=latch, queue_size=100)
  return msg_class


if __name__ == "__main__":
  main(sys.argv[1:])
