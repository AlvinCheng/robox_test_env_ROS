from rosbag import Bag
from tf2_msgs.msg import TFMessage
from geometry_msgs.msg import TransformStamped
import sys
import os
import rospy


def GetTraversabilityLayers(directory):
    have_traversability_file = False
    for file in os.listdir(directory):
        if file[0].isdigit() and os.path.getsize(directory + '/' + file) > 10:
            have_traversability_file = True
            readme = Bag(directory + '/' + file, 'r')
            break

    if not have_traversability_file:
        return (False, {})

    for topic, msg, t in readme:
        if topic == "/traversability_layer_list":
            msg.header.stamp = rospy.Time(0)
            return (True, msg)


def main():
    if(len(sys.argv) != 3):
        print("Usage: python convert_bag.py <-m|-cm|-l|-v> <bag file>")
        return

    sim_mode = False
    mapping_mode = False
    if sys.argv[1] != '-v':
        sim_mode = True
    if sys.argv[1] == '-m':
        mapping_mode = True
    bagname = sys.argv[2]
    bagname_no_ext = os.path.splitext(bagname)[0]
    suffix = "_converted.bag"
    print("\nStart converting")

    have_traversability_file, traversabilty_layers = GetTraversabilityLayers(
        os.path.dirname(bagname))

    # laser = TransformStamped()
    # laser.header.stamp = rospy.Time(0)
    # laser.header.frame_id = "center_of_rotation_link"
    # laser.child_frame_id = "laser"
    # laser.transform.translation.x = -0.12
    # laser.transform.translation.y = 0.
    # laser.transform.translation.z = 0.22
    # laser.transform.rotation.x = 0.
    # laser.transform.rotation.y = 0.
    # laser.transform.rotation.z = 0.
    # laser.transform.rotation.w = 1.

    # base = TransformStamped()
    # base.header.stamp = rospy.Time(0)
    # base.header.frame_id = "center_of_rotation_link"
    # base.child_frame_id = "base_link"
    # base.transform.translation.x = -0.12
    # base.transform.translation.y = 0.
    # base.transform.translation.z = 0.
    # base.transform.rotation.x = 0.
    # base.transform.rotation.y = 0.
    # base.transform.rotation.z = 0.
    # base.transform.rotation.w = 1.

    with Bag(bagname_no_ext + suffix, 'w') as new_bag:
        for topic, msg, t in Bag(bagname, 'r'):
            if topic == '/generic_tf_pub_topic':
                new_bag.write(topic, msg, t)

                tf = TFMessage()
                if sim_mode:
                    if msg.header.frame_id == 'map' and msg.child_frame_id == 'odom':
                        pass
                    else:
                        tf.transforms.append(msg)
                else:
                    tf.transforms.append(msg)

                # if (msg.header.stamp - laser.header.stamp).to_sec() > 0.1:
                #     laser.header.stamp = msg.header.stamp
                #     tf.transforms.append(laser)
                # if (msg.header.stamp - base.header.stamp).to_sec() > 0.1:
                #     base.header.stamp = msg.header.stamp
                #     tf.transforms.append(base)
                new_bag.write("/tf", tf, t)

                if have_traversability_file and (not mapping_mode) and (msg.header.stamp - traversabilty_layers.header.stamp).to_sec() > 5.:
                    traversabilty_layers.header.stamp = msg.header.stamp
                    new_bag.write('/traversability_layer_list',
                                  traversabilty_layers, t)
            elif topic == '/imu/data_raw':
                msg.header.frame_id = 'center_of_rotation_link'
                new_bag.write(topic, msg, t)
            elif topic == '/map' and mapping_mode:
                pass
            else:
                new_bag.write(topic, msg, t)

    print("Finished converting tfs in bag")


if __name__ == "__main__":
    main()
