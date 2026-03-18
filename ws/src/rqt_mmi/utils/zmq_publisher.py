import zmq
import helpers
import config


def init_zmq_publisher(topic_name, msg_type):
    # can be passed by simply calling the constructor instead of the init function:
    # pub = zmqPublisher(topic_name, msg_type)
    return zmqPublisher(topic_name, msg_type)


class zmqPublisher:
    """
    A simple zmqPublisher, based on the rosPublisher and using the same socket communication as the rest of the robot.
    The default is connecting to socket in the init but it is possible to use connect_to_socket=False
    and call connect_to_socket() when needed.
    """
    def __init__(self, topic_name, msg_type, connect_to_socket=True):
        self.topic_name = topic_name
        self.msg_type = msg_type
        self.socket = None
        if connect_to_socket:
            self.connect_to_socket()

    def connect_to_socket(self):
        """
        Receive a port number (list) from helpers.get_topic_ports function and connect to the socket.
        """
        socket_a = "tcp://127.0.0.1:"
        # socket_a = "tcp://localhost:"
        if self.topic_name in list(config.SPECIAL_TOPICS.keys()):
            #ports = [config.PUBLISHER_SPECIAL_TOPICS[self.topic_name]]
            #print self.topic_name, "special ports_lst: ", ports
            port = config.SPECIAL_TOPICS[self.topic_name]
        else:
            port = helpers.get_topic_port(self.topic_name)

        context = zmq.Context()
        self.socket = context.socket(zmq.PUB)
        self.socket.bind(socket_a + port)
        print("publishing on port: {}\n".format(port))

    def publish(self, msg):
        """
        Check if the msg is from the same type as defined and publish it.
        :param msg: a complete MESSAGE object
        """
        if isinstance(msg, self.msg_type):
            self.socket.send(helpers.serialize_msg(msg))
        else:
            print "wrong msg type, can't publish"

    def unregister(self):
        """
        Both unregister() and stop_publishing() are closing the socket.
        unregister() is here to allow you to use the same call as the zmqSubscriber and the ros functions.
        """
        # print self.topic_name, " - closing publisher socket"
        self.socket.close()

    def stop_publishing(self):
        self.unregister()
