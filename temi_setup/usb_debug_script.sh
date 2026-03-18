#!/bin/bash

ROBOX_PASS='Algo!@Robo#$01%10^18'
HOME_FOLDER="${HOME}"
ROBOX_PATH="${HOME_FOLDER}/workspace/Robox/ROS/ws"
TEMI_SETUP_FOLDER="${ROBOX_PATH}/../temi_setup"
ROBOT_CONFIG_DIR="${HOME_FOLDER}/robot_config"

echo "Enable GUI display."
[ `runlevel | cut -d ' ' -f2` -ne 5 ] && echo $ROBOX_PASS | sudo -S init 5
echo $ROBOX_PASS | sudo -S systemctl enable NetworkManager.service
echo $ROBOX_PASS | sudo -S service network-manager restart
echo $ROBOX_PASS | sudo -S systemctl start sshd.service
# HDMI_STATUS_PATH="/sys/devices/platform/display-subsystem/drm/card0/card0-HDMI-A-1/status"
# echo $ROBOX_PASS | sudo -S bash -c "echo on > ${HDMI_STATUS_PATH}; service lightdm restart"

### Manage ADB Rules
ANDROID_VERSION=`adb shell getprop ro.build.version.release | cut -d '.' -f1`
# 1. Delete exiting iptables rules
# adb root
if [ "${ANDROID_VERSION}" = "11" ]; then
  echo "Android 11, use svc usb"
  mode=`adb shell svc usb getFunctions`
  if [ "${mode}" = "rndis" ]; then
    echo "RNDIS is already enabled, need reset"
    adb shell svc usb resetUsbGadget
    sleep 1
    adb shell svc usb setFunctions mtp
    adb wait-for-device
    sleep 2
  fi
  adb shell svc usb setFunctions rndis
  sleep 2
elif [ "${ANDROID_VERSION}" = "7" ]; then
  echo "Android 7, use service call 33"
  adb shell "service call connectivity 33 i32 0"
  adb shell "service call connectivity 33 i32 1"
elif [ "${ANDROID_VERSION}" = "6" ]; then
  # android 6
  echo "Android 6, use service call 30"
  adb shell "service call connectivity 30 i32 0"
  adb shell "service call connectivity 30 i32 1"
else
  echo "default, use service call 30"
  adb shell "service call connectivity 30 i32 0"
  adb shell "service call connectivity 30 i32 1"
fi
adb forward tcp:4443 tcp:4443

# 2. get wlan0 ip
# tablet_wlan0_ip=$(adb shell ifconfig | grep -A 1 'wlan0' | tail -n 1 | cut -d ':' -f 2 | cut -d ' ' -f 1)
# echo "tablet_wlan0_ip is $tablet_wlan0_ip"

# 1. make sure to turn on usb tethering on android's settings and ADB is accessible
robot_usb0_ip="$(ifconfig | grep -A 1 'usb0' | tail -n 1 | cut -d ':' -f 2 | cut -d ' ' -f 1)"
echo "robot_usb0_ip is $robot_usb0_ip"
if [ -z "$robot_usb0_ip" ]; then
  echo "No usb0 ip found, wait another 10 seconds..."
  sleep 10
  robot_usb0_ip="$(ifconfig | grep -A 1 'usb0' | tail -n 1 | cut -d ':' -f 2 | cut -d ' ' -f 1)"
  if [ -z "$robot_usb0_ip" ]; then
    if [ "${ANDROID_VERSION}" = "11" ]; then
      adb shell svc usb setFunctions mtp
      echo "Enable networking and ssh services."
      echo $ROBOX_PASS | sudo -S service network-manager restart
    fi
    exit 1
  fi
fi

if ps -C frpc >/dev/null
then
  echo "FRPC is running already"
else
  echo "Starting FRPC service..."
  killall frpc
  SN_NUMBER=$(cat ${ROBOT_CONFIG_DIR}/name.txt)
  sed -i "s/ssh/${SN_NUMBER}/" ${TEMI_SETUP_FOLDER}/frpc/frpc.ini
  ${TEMI_SETUP_FOLDER}/frpc/frpc -c ${TEMI_SETUP_FOLDER}/frpc/frpc.ini > /tmp/frpc.log &
fi

ZMQ_PORT_START_NUM=11000
ZMQ_TOPICS_NUM_COUNT=`wc -l ~/workspace/Robox/ROS/ws/res/generic_lib/defines_topics.h | awk '{ print $1 }'`
ZMQ_PORT_END_NUM=$((${ZMQ_PORT_START_NUM} + ${ZMQ_TOPICS_NUM_COUNT}))

USE_IPTABLES=0

if [ ${USE_IPTABLES} -eq 1 ]; then
  # 2. POSTROUTING - will make ports sent from robot to apear as they were sent from android
  # adb shell iptables -t nat -A POSTROUTING ! -d $robot_usb0_ip -o wlan0 -j SNAT --to-source $tablet_wlan0_ip


  # 3. PREROUTING - will make port sent to android-tablet go to robots (*** ORDER IS IMPORTANT)
  # preroute only specific port (2222) to specific port at destination (22) for example route your ssh connection
  echo "Set IP tables."

  adb shell iptables -F
  adb shell iptables -t nat -F PREROUTING

  adb shell iptables -A PREROUTING -t nat -p tcp -i wlan0 -j DNAT --dport 2222 --to-destination $robot_usb0_ip:22
  # preroute all ports to all ports at destination

  echo "Forwarding ports: ${ZMQ_PORT_START_NUM} -> ${ZMQ_PORT_END_NUM}"
  adb shell iptables -A PREROUTING -t nat -p tcp -i wlan0 -j DNAT --match multiport --dports ${ZMQ_PORT_START_NUM}:${ZMQ_PORT_END_NUM} --to-destination $robot_usb0_ip
  # TF ports
  adb shell iptables -A PREROUTING -t nat -p tcp -i wlan0 -j DNAT --match multiport --dports 11900:11905 --to-destination $robot_usb0_ip
  # udp ports for rviz control
  adb shell iptables -A PREROUTING -t nat -p udp -i wlan0 -j DNAT --match multiport --dports 11995:12000 --to-destination $robot_usb0_ip

  echo "Done Manage ADB Rules"
  # adb shell iptables -t nat -L -n -v
  echo "Enable USB tcpip and tethering."
  (sleep 5; adb tcpip 5555) &
  ### Manage Robot ip_table rules
  # 1. OUTPUT - route outgoing traffic from robot-launcher IP to robot-robot
  # robot_password='Algo!@Robo#$01%10^18'
  # echo "Considering robot_password: $robot_password"
  # echo $robot_password | sudo -S iptables -F
  # echo $robot_password | sudo -S iptables -t nat -F
  # echo $robot_password | sudo -S iptables -t nat -A OUTPUT -d $tablet_wlan0_ip -j DNAT --to-destination $robot_usb0_ip
  # echo "Done routing outgoing traffic from robot-launcher IP to robot-robot"
else
  # adb tcpip 5555 # somehow this is taking too much time or something, not sure
  # sleep 2
  # adb wait-for-device


  # if device is not rooted, we could not use iptables
  echo "Start creating reverse rules."
  adb reverse tcp:2222 tcp:22

  n=${ZMQ_PORT_START_NUM}
  while [ $n -le ${ZMQ_PORT_END_NUM} ]
  do
    # echo "Running $n time"
    adb reverse tcp:${n} tcp:${n}
    n=$(( $n+1 ))
  done

  n=11900
  while [ $n -le 11905 ]
  do
    # echo "Running $n time"
    adb reverse tcp:${n} tcp:${n}
    n=$(( $n+1 ))
  done

  n=11995
  while [ $n -le 12000 ]
  do
    # echo "Running $n time"
    adb reverse tcp:${n} tcp:${n}
    n=$(( $n+1 ))
  done
  
fi

echo "Done."