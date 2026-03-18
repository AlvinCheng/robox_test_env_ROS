import time
from io import BytesIO
from multiprocessing import Process, Queue

import zmq
from geometry_msgs.msg import PoseStamped
from geometry_msgs.msg import PointStamped
from rospy.msg import deserialize_messages
import zmq_pub
import zmq_echo
import config


def wait_for_nav_msg():
  port = "11995"
  context = zmq.Context.instance()
  subscriber = context.socket(zmq.SUB)
  socket_a = "tcp://*:" + str(port)
  subscriber.bind(socket_a)
  try:
    subscriber.setsockopt_string(zmq.SUBSCRIBE, '')
  except TypeError:
    subscriber.setsockopt(zmq.SUBSCRIBE, b'')
  while True:
    print("waiting on: {}".format(socket_a))
    data = subscriber.recv(copy=False)

    msg = PoseStamped()
    l = []
    sio = BytesIO()
    sio1 = BytesIO()
    sio.write(data)
    sio1.write(data)
    try:
      deserialize_messages(sio, l, PoseStamped)

      if l:
        for msg_list in l:
          print(str(msg_list) + "\n")
        else:
          print("no ser")
    except Exception:
      msg.deserialize(sio1.getvalue())

      print(str(msg) + "\n")

    socket_a = "tcp://127.0.0.1:"
    topic = "/move_base_simple/goal"
    port = zmq_pub.get_topic_port(topic)

    context = zmq.Context()
    socket = context.socket(zmq.PUB)
    print(socket_a + port)
    socket.bind(socket_a + port)

    socket.send(data)
    time.sleep(1)
    socket.send(data)


def wait_for_clicked_msg():
  port = "11996"
  context = zmq.Context.instance()
  subscriber = context.socket(zmq.SUB)
  socket_a = "tcp://*:" + str(port)
  subscriber.bind(socket_a)
  try:
    subscriber.setsockopt_string(zmq.SUBSCRIBE, '')
  except TypeError:
    subscriber.setsockopt(zmq.SUBSCRIBE, b'')
  while True:
    print("waiting on: {}".format(socket_a))
    data = subscriber.recv(copy=False)

    msg = PointStamped()
    l = []
    sio = BytesIO()
    sio1 = BytesIO()
    sio.write(data)
    sio1.write(data)
    try:
      deserialize_messages(sio, l, PoseStamped)

      if l:
        for msg_list in l:
          print(str(msg_list) + "\n")
        else:
          "no ser"
    except Exception:
      msg.deserialize(sio1.getvalue())

      print(str(msg) + "\n")

    socket_a = "tcp://127.0.0.1:"
    topic = "/clicked_point"
    port = zmq_pub.get_topic_port(topic)

    context = zmq.Context()
    socket = context.socket(zmq.PUB)
    print(socket_a + port)
    socket.bind(socket_a + port)

    socket.send(data)
    time.sleep(1)
    socket.send(data)


def wait_for_2D_estimation_msg():
  port = "11997"
  context = zmq.Context.instance()
  subscriber = context.socket(zmq.SUB)
  socket_a = "tcp://*:" + str(port)
  subscriber.bind(socket_a)
  try:
    subscriber.setsockopt_string(zmq.SUBSCRIBE, '')
  except TypeError:
    subscriber.setsockopt(zmq.SUBSCRIBE, b'')
  while True:
    print("waiting on: {}".format(socket_a))
    data = subscriber.recv(copy=False)

    msg = PointStamped()
    l = []
    sio = BytesIO()
    sio1 = BytesIO()
    sio.write(data)
    sio1.write(data)
    try:
      deserialize_messages(sio, l, PoseStamped)

      if l:
        for msg_list in l:
          print(str(msg_list) + "\n")
        else:
          "no ser"
    except Exception:
      msg.deserialize(sio1.getvalue())

      print(str(msg) + "\n")

    socket_a = "tcp://127.0.0.1:"
    topic = "/initialpose"
    port = zmq_pub.get_topic_port(topic)

    context = zmq.Context()
    socket = context.socket(zmq.PUB)
    print(socket_a + port)
    socket.bind(socket_a + port)

    socket.send(data)
    time.sleep(1)
    socket.send(data)


if __name__ == "__main__":
  Process(target=wait_for_nav_msg, args=()).start()
  Process(target=wait_for_clicked_msg, args=()).start()
  Process(target=wait_for_2D_estimation_msg, args=()).start()
