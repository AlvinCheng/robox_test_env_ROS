#!/bin/bash

#input a MAC address as arg 1, then output a MAC address right after input
#ie. input 00:11:22:33:44:55, output 00:11:22:33:44:56
#from xx:xx:xx:xx:xx:xx to decimal number
MAC_ADDRESS_IN_DECIMAL=0
MAC_ADDRESS=''
function mac_to_num()
{
 num=0
 significant=`printf %d 0x10000000000`
 for i in {1,4,7,10,13,16}
 do
  str=`expr substr $1 $i 2`
  m=`printf %d 0x$str`
  n=`expr $m \* $significant`
  significant=`expr $significant \/ 256`
  num=`expr $num + $n`
 done
 MAC_ADDRESS_IN_DECIMAL=$num
 return 0
}
#inverse convertion
function num_to_mac()
{
 num=$1
 str=''
 for i in {0..5}
 do
  n=`expr $num % 256`
  num=`expr $num \/ 256`
  n=`printf %02x $n`
  str=$n:$str
 done
 MAC_ADDRESS=${str%:}
 return 0
}

BT_MAC_FILE="/data/misc/bluetooth/bdaddr"
WIFI_MAC_FILE="/sys/class/net/wlan0/address"

IS_BT_MAC_EXIST=$(adb shell "[ -f $BT_MAC_FILE ] || echo 1")
IS_WIFI_MAC_EXIST=$(adb shell "[ -f $WIFI_MAC_FILE ] || echo 1")

if [ -z "$IS_BT_MAC_EXIST" ]; then
  echo "$BT_MAC_FILE  already exist....."
  adb shell "cat $BT_MAC_FILE"
else
  echo "$BT_MAC_FILE NOT exist."
  if [ -z "$IS_WIFI_MAC_EXIST" ]; then
    echo "$WIFI_MAC_FILE exist."
    WIFI_MAC=`adb shell "cat $WIFI_MAC_FILE"`
    echo "WIFI Address: $WIFI_MAC"
    LEN=$(echo ${#WIFI_MAC})
    echo $LEN
    if [ $LEN -eq 18 ]; then
      echo "Length check pass, start magic."
      mac_to_num $WIFI_MAC
      num_to_mac `expr $MAC_ADDRESS_IN_DECIMAL + 1`
      echo "New BT MAC: $MAC_ADDRESS"
      adb shell "echo '$MAC_ADDRESS' > $BT_MAC_FILE"
      # read back test
      echo "Read Back Test:"
      adb shell "cat $BT_MAC_FILE"
    else
      echo "Length check failed, exit."
    fi
  else
    echo "$WIFI_MAC_FILE does NOT exist....."
  fi
fi