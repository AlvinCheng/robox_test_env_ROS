import threading
import zmq
import zmq.ssh
import helpers
import config


def init_zmq_subscriber(topic_name, msg_type, callback_function=None, start_listening=False):
    # can be passed by simply calling the constructor instead of the init function:
    # sub = zmqSubscriber(topic_name, msg_type, hz, callback_function, start_listening)
    return zmqSubscriber(topic_name, msg_type, callback_function, start_listening)


class zmqSubscriber:
    """
     A simple zmqSubscriber, based on the rosSubscriber and using the same socket communication as the rest of the robot.
     The default is connecting to socket in the init but it is possible to use start_listening=False
     and call start_listening() when needed.
     """
    def __init__(self, topic_name, msg_type, callback_function=None, start_listening=True):
        self.topic_name = topic_name
        self.msg_type = msg_type
        # self.hz = hz  # doing nothing for now
        self.initialized = start_listening
        self.ports = []
        if self.topic_name in list(config.SPECIAL_NODES.keys()):
            self.ports =(helpers.get_topic_ports(topic_name))
        self.ports.append(helpers.get_topic_port(topic_name))

        if callback_function:
            self.callback_function = callback_function
        else:
            self.last_100_msgs_lst = []
            self.callback_function = self.generic_callback

        if start_listening:
            self.start_listening()

    def start_listening(self):
        """
        Create a thread for each port in the ports list (in case of multiple publishers) and starts listening.
        """
        for port in self.ports:
            t = threading.Thread(target=self.run, args=(port,))
            t.daemon = True  # This thread dies when main thread exits.
            t.start()

    def unregister(self):
        self.initialized = False

    def run(self, port):
        self.initialized = True
        socket_a = "tcp://localhost:"
        context = zmq.Context()
        #socket = context.socket(zmq.SUB)
        subscriber = context.socket(zmq.SUB)
        try:
            subscriber.setsockopt_string(zmq.SUBSCRIBE, '')
        except TypeError:
            subscriber.setsockopt(zmq.SUBSCRIBE, b'')

        try:
            subscriber.connect(socket_a + str(port))
        except Exception:
            print(port)
        #socket.connect("tcp://127.0.0.1:%s" % port)
        print(socket_a + str(port)) 
        # topic_filter = self.topic_name
        #topic_filter = ""
        #socket.setsockopt(zmq.SUBSCRIBE, topic_filter)

        while self.initialized:
            data_string = subscriber.recv()
            deserialized_data = helpers.deserialize_msg(data_string, self.msg_type)
            self.callback_function(deserialized_data)

        # print self.topic_name, " - closing subscriber socket"
        subscriber.close()

    def generic_callback(self, msg):
        """
        The zmqSubscriber is using the generic callback if no callback function were given in the init.
        This callback saves a list of the last 100 msgs. (self.last_100_msgs_lst)
        :param msg: Deserialized msg.
        """
        print "in generic_callback, got:\n\t", msg
        self.last_100_msgs_lst.append(msg)
        if len(self.last_100_msgs_lst) > 100:
            self.last_100_msgs_lst.pop(0)
