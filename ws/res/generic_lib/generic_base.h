#ifndef GENERIC_BASE_H
#define GENERIC_BASE_H

#include <ros/ros.h>
#include <unistd.h>

#include <chrono>
#include <ctime>
#include <fstream>
#include <string>
#include <thread>

#ifdef ZMQ_MSG_SYS

#endif
#include <generic_lib/defines.h>
#include <generic_lib/files_management.h>
#include <generic_lib/tools/zmq_multicast_pub.h>
#include <std_msgs/String.h>
#include <temi_logger.h>


#include <mutex>

namespace generic_lib {
namespace tools {

class GenericBase {
 public:
#ifdef ROS_MSG_SYS
  static ros::NodeHandle* nh_;
  static void create_node_handler();
  static void set_node_handler(ros::NodeHandle nh);

  static bool nh_init;
#elif ZMQ_MSG_SYS
  static bool ctx_killed;
  static zmq::context_t ctx_;
  std::recursive_mutex static_items_mutex_;
  static std::map<std::string, std::string> static_topic_to_port_map;
  static std::map<std::string, std::string> static_service_to_port_map;

  static std::string get_socket_str_from_topic_name(std::string topic_name);
  static std::string get_socket_str_from_service_name(std::string sevice_name);
  void read_zmq_topic_to_port_file();
  void read_zmq_service_to_port_file();

  static std::string get_hm_socket_address_from_node_num(int node_num);
  static std::string get_hm_ka_socket_address_from_node_num(int node_num);
  static std::string get_syscommand_socket_address_from_node_num(int node_num);
#endif

  //    static recursive_mutex pub_mutex;

  std::string node_name_;
  std::string topic_name_;
  std::string socket_address_;
  int linger_ = 100;
  int num_of_msgs_;
  bool defined_;

  GenericBase();
  virtual ~GenericBase();
};

}  // namespace tools
}  // namespace generic_lib

using GenericBase = generic_lib::tools::GenericBase;

#endif  // h file
