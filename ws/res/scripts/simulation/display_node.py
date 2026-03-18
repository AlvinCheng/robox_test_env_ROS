#!/usr/bin/env python

import logging
import math
import rospy
import tf
import tf_conversions as tfc
from visualization_msgs.msg import Marker
from visualization_msgs.msg import MarkerArray
from geometry_msgs.msg import TransformStamped
from geometry_msgs.msg import PoseWithCovarianceStamped
from geometry_msgs.msg import PoseStamped
from geometry_msgs.msg import Pose
from geometry_msgs.msg import Point
from nav_msgs.msg import Path

import sys
import os

sys.path.insert(0, "../../../devel/lib/python3/dist-packages/")
from generic_lib.srv import SlamInterface, SlamInterfaceResponse
from generic_lib.srv import RelocalizationInterface, RelocalizationInterfaceRequest, RelocalizationInterfaceResponse
from generic_lib.msg import TraversabilityLayerList

home_directory = os.path.expanduser("~")
# logging.basicConfig(filename=home_directory + "/logs/simulation.log")


def ConvertTransformToPose(transform):
    pose = Pose()
    pose.position.x = transform.translation.x
    pose.position.y = transform.translation.y
    pose.position.z = transform.translation.z
    pose.orientation = transform.rotation
    return pose


class DisplayNode:
    def __init__(self, option):
        self.option = option
        self.initial_pose_obtained = False
        self.no_movement_duration = rospy.Duration(0)
        self.tf_listener = tf.TransformListener()

        self.generic_tf_subscriber = rospy.Subscriber(
            "/generic_tf_pub_topic", TransformStamped, self.HandleGenericTfMessage)
        self.layer_subscriber = rospy.Subscriber(
            "/traversability_layer_list", TraversabilityLayerList, self.HandleLayerMessage)

        self.sim_path = Path()
        self.sim_path_publisher = rospy.Publisher(
            "/sim_path", Path, queue_size=1)

        self.odom_to_map_initialized = False
        self.actual_odom_to_map = tfc.Frame()
        self.actual_path = Path()
        self.actual_path_publisher = rospy.Publisher(
            "/actual_path", Path, queue_size=1)

        self.traversability_publisher = rospy.Publisher(
            "/traversability_layers", MarkerArray, queue_size=1)

        if self.option != "-v":
            rospy.wait_for_service("/slam_interface")
            self.slam_service = rospy.ServiceProxy(
                "/slam_interface", SlamInterface)

        if self.option == "-ml":
            rospy.wait_for_service("/enable_relocation")
            self.relocation_service = rospy.ServiceProxy(
                "/enable_relocation", RelocalizationInterface)
            self.initialpose_subscriber = rospy.Subscriber(
                "/initialpose", PoseWithCovarianceStamped, self.HandleInitialPoseMessage)

    def HandleInitialPoseMessage(self, msg):
        print("Send initial pose \n {}".format(msg))
        relocation_response = RelocalizationInterfaceResponse()
        relocation_response_normal = True

        try:
            # keep the param the same as relocation module
            relocation_request = RelocalizationInterfaceRequest()
            relocation_request.range = 8.0
            relocation_request.angle = 120.0
            relocation_request.window_center_pose = msg.pose.pose
            # relocation_response = self.relocation_service(8.0, 120.0, msg.pose.pose)
            relocation_response = self.relocation_service(relocation_request)
            print("Received response \n {}".format(relocation_response))
        except rospy.ServiceException as exc:
            relocation_response_normal = False
            print("ServiceException: \n {}".format(str(exc)))

        initial_pose = msg.pose.pose
        if relocation_response_normal and relocation_response.status == 0:
            initial_pose = relocation_response.relocate_pose
        else:
            print("Relocation Failed.")

        slam_response = SlamInterfaceResponse()
        try:
            # path and timestamp is not used in this state, so , it's fine!
            slam_response = self.slam_service(
                5, home_directory + "/slam_state.pbstream", initial_pose, msg.header.stamp)
        except rospy.ServiceException as exc:
            print("ServiceException: \n {} ".format(str(exc)))
        if slam_response.status != 0:
            print("load state failed")

    def HandleGenericTfMessage(self, msg):
        if msg.header.frame_id == "odom" and msg.child_frame_id == "center_of_rotation_link":
            if not self.odom_to_map_initialized:
                return
            wheel_in_odom = tfc.fromMsg(ConvertTransformToPose(msg.transform))
            wheel_in_map = self.actual_odom_to_map * wheel_in_odom

            pose = PoseStamped()
            pose.header.stamp = msg.header.stamp
            pose.header.frame_id = "map"
            pose.pose.position = tfc.toMsg(wheel_in_map).position
            pose.pose.orientation = tfc.toMsg(wheel_in_map).orientation

            self.actual_path.header = pose.header
            self.actual_path.poses.append(pose)

            if self.option != "-v" and self.option != "-m" and not self.initial_pose_obtained:
                self.initial_pose_obtained = True
                try:
                    slam_type = 2 if self.option == "-cm" else 3
                    response = self.slam_service(
                        slam_type, home_directory + "/slam_state.pbstream", pose.pose, msg.header.stamp)
                except rospy.ServiceException as exc:
                    logging.warning(
                        "Service did not process request: " + str(exc))

                if response.status != 0:
                    logging.warning("load state failed")

        elif msg.header.frame_id == "map" and msg.child_frame_id == "odom":
            self.actual_odom_to_map = tfc.fromMsg(
                ConvertTransformToPose(msg.transform))
            self.odom_to_map_initialized = True

    def HandleLayerMessage(self, msg):
        id = 0
        traversability_markers = MarkerArray()
        for layer in msg.traversability_layers:
            layer_marker = Marker()
            layer_marker.header = layer.header
            layer_marker.header.frame_id = "map"
            layer_marker.action = layer_marker.ADD
            layer_marker.type = layer_marker.LINE_STRIP
            layer_marker.color.a = 1.0
            layer_marker.id = id
            id += 1
            layer_marker.pose.orientation.w = 1.0
            layer_marker.scale.x = layer_marker.scale.y = layer_marker.scale.z = 0.1

            if layer.layer_category == 3:  # virtual wall
                layer_marker.ns = "virtual_wall"
                layer_marker.color.r = 1.0
            elif layer.layer_category == 4:  # location
                layer_marker.ns = "location"
                layer_marker.color.b = 1.0
                layer_marker.type = layer_marker.POINTS
                layer_marker.scale.x = layer_marker.scale.y = layer_marker.scale.z = 0.2
            elif layer.layer_category == 0:  # green path
                layer_marker.ns = "green_path"
                layer_marker.color.g = 1.0
            else:
                return

            for pose in layer.layer_poses:
                point = Point()
                point.x = pose.x
                point.y = pose.y
                layer_marker.points.append(point)
            traversability_markers.markers.append(layer_marker)
        self.traversability_publisher.publish(traversability_markers)

    def SpinOnce(self):
        self.actual_path_publisher.publish(self.actual_path)

        if self.option == "-v":
            return

        try:
            stamp = rospy.Time.now()
            position, orientation = self.tf_listener.lookupTransform(
                "/map", "/center_of_rotation_link", rospy.Time(0))
        except (tf.LookupException, tf.ConnectivityException, tf.ExtrapolationException):
            logging.warning("failed to get transform")
            return

        # if self.option != "-v" and self.option != "-l" and len(self.sim_path.poses) > 0:
        #     prev_stamp = self.sim_path.poses[-1].header.stamp
        #     prev_position = self.sim_path.poses[-1].pose.position
        #     distance = math.sqrt((position[0] - prev_position.x)
        #                          ** 2 + (position[1] - prev_position.y)**2)
        #     if distance < 0.025:
        #         self.no_movement_duration += stamp - prev_stamp
        #     else:
        #         self.no_movement_duration = rospy.Duration(0)

        #     if self.no_movement_duration.to_sec() > 10.:
        #         try:
        #             response = self.slam_service(
        #                 4, home_directory + "/slam_state.pbstream", Pose(), stamp)
        #         except rospy.ServiceException as exc:
        #             logging.warning(
        #                 "Service did not process request: " + str(exc))

        #         if response.status != 0:
        #             logging.warning("save state failed")
        #         else:
        #             logging.info("save state succeeded")

        pose = PoseStamped()
        pose.header.stamp = stamp
        pose.header.frame_id = "map"
        pose.pose.position.x = position[0]
        pose.pose.position.y = position[1]
        pose.pose.position.z = position[2]
        pose.pose.orientation.x = orientation[0]
        pose.pose.orientation.y = orientation[1]
        pose.pose.orientation.z = orientation[2]
        pose.pose.orientation.w = orientation[3]

        self.sim_path.header = pose.header
        self.sim_path.poses.append(pose)
        self.sim_path_publisher.publish(self.sim_path)


if __name__ == "__main__":
    rospy.init_node("display_node")
    option = "-v"
    if len(sys.argv) == 2:
        option = sys.argv[1]

    node = DisplayNode(option)

    rate = rospy.Rate(20)
    while not rospy.is_shutdown():
        node.SpinOnce()
        rate.sleep()
