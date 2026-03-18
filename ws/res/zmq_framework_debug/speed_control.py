import time
from io import BytesIO
from multiprocessing import Process, Queue

import zmq
from geometry_msgs.msg import PoseStamped
from geometry_msgs.msg import PointStamped
from geometry_msgs.msg import Twist
from rospy.msg import deserialize_messages
import zmq_pub
import zmq_echo
import config

if __name__ == "__main__":
  socket_a = "tcp://0.0.0.0:"
  topic = "/RosAria/cmd_vel"
  port = zmq_pub.get_topic_port(topic)

  context = zmq.Context()
  socket = context.socket(zmq.PUB)
  print(socket_a + port)
  socket.bind(socket_a + port)

  # Create a Twist message and add linear x and angular z values
  move_cmd = Twist()
  # speed list: linear_x, angular_z, count of publishing(50ms per 1 cmd)
  speed_list = [(0.0, 1.5, 100), (0.0, 0.0, 3), (0.0, 1.5, 100)]
  move_cmd.linear.x = 1.0
  move_cmd.angular.z = 1.0

  rate = 20.0
  for item in speed_list:

    count = 0
    while count < item[2]:
      now = time.time()  # get the time

      move_cmd.linear.x = item[0]
      move_cmd.angular.z = item[1]

      print("Sending on: {}, count {}".format(socket_a + port, count))
      s2 = BytesIO()
      move_cmd.serialize(s2)
      print(move_cmd)
      data = s2.getvalue()

      socket.send(data)
      elapsed = time.time() - now  # how long was it running?
      time.sleep((1.0 / float(rate)) - elapsed)  # sleep accordingly so the full iteration
      count += 1
