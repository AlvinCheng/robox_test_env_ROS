#!/bin/bash
USER='Algo!@Robo#$01%10^18'
echo $USER |sudo -S apt install ntpdate -y
echo $USER |sudo -S timedatectl set-ntp true
echo $USER |sudo -S hwclock --systohc
timedatectl status
