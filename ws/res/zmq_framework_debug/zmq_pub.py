import sys

import rosgraph
import roslib

import zmq
from nav_msgs.msg import OccupancyGrid
from rospy.msg import serialize_message
from rostopic import ROSTopicException
from sensor_msgs.msg import LaserScan
from std_msgs.msg import String
from std_msgs.msg import Int16

from io import BytesIO
from io import BytesIO

import rospy
import genpy
import yaml
import time

SPECIAL_TOPICS = {
    "/syscommand": "11300",
    "/command": "11600",
    "/Tilt/set_angle": "11612",
    "/Tilt/closed_loop_speed": "11607",
    "/Tilt/equalizer": "11620"
}


def main(argv):
  socket_a = "tcp://127.0.0.1:"
  topic = argv[0]
  if topic in list(SPECIAL_TOPICS.keys()):
    port = SPECIAL_TOPICS[topic]
  else:
    port = get_topic_port(topic)
  context = zmq.Context()
  socket = context.socket(zmq.PUB)
  argv = ['rostopic', 'pub'] + argv
  print("publishing on port: {}\n".format(port))
  try:
    socket.bind(socket_a + port)
    time.sleep(1)

    options, msg = parse(argv)
    # msg = OccupancyGrid()
    # msg.data = [1] * 10000
    s1 = BytesIO()
    s2 = BytesIO()
    serialize_message(s1, 2, msg)
    msg.serialize(s2)
    d1 = s1.getvalue()
    d2 = s2.getvalue()
    counter = 0
    while True:
      now = time.time()  # get the time
      elapsed = time.time() - now  # how long was it running?

      # socket.send(d1)
      socket.send(d2)
      # socket.send_multipart(s2.buflist)

      counter += 1
      print("sent: ", counter)
      if options.rate:
        time.sleep((1.0 / float(options.rate)) - elapsed)  # sleep accordingly so the full iteration
      elif options.once:
        print("Close socket")
        socket.close()
        break
      else:
        input("Press any key to send again \n")

      # print("Count: {} {} {}\n".format(counter, options.counts, counter > options.counts))
      if counter >= int(options.counts):
        socket.close()
        break
  except KeyboardInterrupt as key:
    print("Close socket")
    socket.close()


def create_publisher(topic_name, topic_type, latch):
  """
    Create rospy.Publisher instance from the string topic name and
    type. This is a powerful method as it allows creation of
    rospy.Publisher and Message instances using the topic and type
    names. This enables more dynamic publishing from Python programs.
    :param topic_name: name of topic, ``str``
    :param topic_type: name of topic type, ``str``
    :param latch: latching topic, ``bool``
    :returns: topic :class:`rospy.Publisher`, :class:`Message` class
    """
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


def _resource_name_package(name):
  """
    pkg/typeName -> pkg, typeName -> None

    :param name: package resource name, e.g. 'std_msgs/String', ``str``
    :returns: package name of resource, ``str``
    """
  if not '/' in name:
    return None
  return name[:name.find('/')]


def parse(argv):
  """
    Parse 'pub' command arguments and run command. Will cause a system
    exit if command-line argument parsing fails.
    :param argv: command-line arguments
    :param argv: [str]
    :raises: :exc:`ROSTopicException` If call command cannot be executed
    """
  args = argv[2:]
  from optparse import OptionParser
  parser = OptionParser(usage="usage: %prog pub /topic type [args...]", prog='rostopic')
  parser.add_option("-v", dest="verbose", default=False, action="store_true", help="print verbose output")
  parser.add_option("-r",
                    "--rate",
                    dest="rate",
                    default=None,
                    help="publishing rate (hz).  For -f and stdin input, this defaults to 10.  Otherwise it is not set.")
  parser.add_option("-1", "--once", action="store_true", dest="once", default=True, help="publish one message and exit")
  parser.add_option("-f", '--file', dest="file", metavar='FILE', default=None, help="read args from YAML file (Bagy)")
  parser.add_option("-l",
                    '--latch',
                    dest="latch",
                    default=False,
                    action="store_true",
                    help="enable latching for -f, -r and piped input.  This latches the first message.")
  parser.add_option("-s",
                    '--substitute-keywords',
                    dest="substitute_keywords",
                    default=False,
                    action="store_true",
                    help="When publishing with a rate, performs keyword ('now' or 'auto') substitution for each message")
  parser.add_option("-c", '--counts', dest="counts", default=2000000000, help="enabling timeout after counts")
  # parser.add_option("-p", '--param', dest="parameter", metavar='/PARAM', default=None,
  #                  help="read args from ROS parameter (Bagy format)")

  (options, args) = parser.parse_args(args)
  if options.rate is not None:
    options.once = False
    # if options.once:
    #     parser.error("You cannot select both -r and -1 (--once)")
    try:
      rate = float(options.rate)
    except ValueError:
      parser.error("rate must be a number")
    if rate <= 0:
      parser.error("rate must be greater than zero")
  else:
    # we will default this to 10 for file/stdin later
    rate = None

  # validate args len
  if len(args) == 0:
    parser.error("/topic must be specified")
  if len(args) == 1:
    parser.error("topic type must be specified")
  if 0:
    if len(args) > 2 and options.parameter:
      parser.error("args confict with -p setting")

  if len(args) > 2 and options.file:

    parser.error("args confict with -f setting")
  topic_name, topic_type = args[0], args[1]

  # type-case using YAML
  try:
    pub_args = []
    for arg in args[2:]:
      pub_args.append(yaml.safe_load(arg))
  except Exception as e:
    parser.error("Argument error: " + str(e))

  # if no rate, or explicit latch, we latch
  latch = (rate == None) or options.latch
  msg_class = create_publisher(topic_name, topic_type, latch)

  if 0 and options.parameter:
    param_name = rosgraph.names.script_resolve_name('rostopic', options.parameter)
    if options.once:
      param_publish_once(pub, msg_class, param_name, rate, options.verbose)
    else:
      param_publish(pub, msg_class, param_name, rate, options.verbose)

  elif not pub_args and len(msg_class.__slots__):
    if not options.file and sys.stdin.isatty():
      parser.error("Please specify message values")
    # stdin/file input has a rate by default
    if rate is None and not options.latch and not options.once:
      rate = 10.
    stdin_publish(pub, msg_class, rate, options.once, options.file, options.verbose)
  else:
    return options, argv_publish(msg_class, pub_args, rate, options.once, options.verbose, substitute_keywords=options.substitute_keywords)


def argv_publish(msg_class, pub_args, rate, once, verbose, substitute_keywords=False):
  return publish_message(msg_class, pub_args, rate, once, verbose=verbose, substitute_keywords=substitute_keywords)


def publish_message(msg_class, pub_args, rate=None, once=False, verbose=False, substitute_keywords=False):
  """
    Create new instance of msg_class, populate with pub_args, and publish. This may
    print output to screen.

    :param pub: :class:`rospy.Publisher` instance for topic
    :param msg_class: Message type, ``Class``
    :param pub_args: Arguments to initialize message that is published, ``[val]``
    :param rate: publishing rate (hz) or None for just once, ``int``
    :param once: publish only once and return, ``bool``
    :param verbose: If ``True``, print more verbose output to stdout, ``bool``
    """
  msg = msg_class()

  _fillMessageArgs(msg, pub_args)
  return msg


def _fillMessageArgs(msg, pub_args):
  try:
    # Populate the message and enable substitution keys for 'now'
    # and 'auto'. There is a corner case here: this logic doesn't
    # work if you're publishing a Header only and wish to use
    # 'auto' with it. This isn't a troubling case, but if we start
    # allowing more keys in the future, it could become an actual
    # use case. It greatly complicates logic because we'll have to
    # do more reasoning over types. to avoid ambiguous cases
    # (e.g. a std_msgs/String type, which only has a single string
    # field).

    # allow the use of the 'now' string with timestamps and 'auto' with header
    now = rospy.Time()
    import std_msgs.msg
    keys = {'now': now, 'auto': std_msgs.msg.Header(stamp=now)}
    genpy.message.fill_message_args(msg, pub_args, keys=keys)
  except genpy.MessageException as e:
    raise ROSTopicException(str(e) + "\n\nArgs are: [%s]" % genpy.message.get_printable_message_args(msg))


def get_topic_port(topic_name):
  import os
  HOME_FOLDER = os.path.expanduser("~")
  line_number = 0
  port_start = 0
  with open(os.path.join(HOME_FOLDER, "workspace/Robox/ROS/ws/res/generic_lib/defines_topics.h"), 'r') as f:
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

    with open(os.path.join(HOME_FOLDER, "workspace/Robox/ROS/ws/res/generic_lib/defines.h"), 'r') as p:

      lines = p.readlines()
      for line in lines:
        if "#define ZMQ_PORT_START_NUM " in line:
          for l in line.split():
            if l.isdigit():
              port_start = int(l)
              break
          break

  return str(port_start + line_number)


if __name__ == "__main__":
  main(sys.argv[1:])
