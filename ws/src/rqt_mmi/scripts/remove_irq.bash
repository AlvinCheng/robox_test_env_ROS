#!/bin/bash
ROBOX_PASS='Algo!@Robo#$01%10^18'
{
	echo $ROBOX_PASS | sudo -S mv /etc/init/irqbalance.conf /etc/init/irqbalance.conf.disabled
#	echo $ROBOX_PASS | sudo -S killall -9 irqbalance
#	echo $ROBOX_PASS | sudo -S apt remove --purge irqbalance -y
} || {
	echo "catch"
	exit 0
}

