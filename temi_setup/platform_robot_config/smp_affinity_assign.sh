#!/bin/bash
ROBOX_PASS='Algo!@Robo#$01%10^18'

echo "1. Remove old not needed services."
echo $ROBOX_PASS | sudo -S killall -9 irqbalance
echo $ROBOX_PASS | sudo -S update-rc.d irqbalance stop
echo $ROBOX_PASS | sudo -S update-rc.d irqbalance remove
echo $ROBOX_PASS | sudo -S update-rc.d ondemand stop
echo $ROBOX_PASS | sudo -S update-rc.d ondemand remove

echo "2. Setup cpu governors."
echo $ROBOX_PASS | sudo -S bash -c "echo performance > /sys/devices/system/cpu/cpu0/cpufreq/scaling_governor"
echo $ROBOX_PASS | sudo -S bash -c "echo performance > /sys/devices/system/cpu/cpu1/cpufreq/scaling_governor"
echo $ROBOX_PASS | sudo -S bash -c "echo performance > /sys/devices/system/cpu/cpu2/cpufreq/scaling_governor"
echo $ROBOX_PASS | sudo -S bash -c "echo performance > /sys/devices/system/cpu/cpu3/cpufreq/scaling_governor"
echo $ROBOX_PASS | sudo -S bash -c "echo performance > /sys/devices/system/cpu/cpu4/cpufreq/scaling_governor"
echo $ROBOX_PASS | sudo -S bash -c "echo performance > /sys/devices/system/cpu/cpu5/cpufreq/scaling_governor"
echo $ROBOX_PASS | sudo -S bash -c "echo performance > /sys/devices/system/cpu/cpu6/cpufreq/scaling_governor"
echo $ROBOX_PASS | sudo -S bash -c "echo performance > /sys/devices/system/cpu/cpu7/cpufreq/scaling_governor"
echo $ROBOX_PASS | sudo -S bash -c "echo performance > /sys/devices/platform/ff9a0000.gpu/devfreq/ff9a0000.gpu/governor"

echo "3. Setup irq affinities."
# MAX_WAIT_TIME=20
# set_irq_affinity() {
#     if [[ $# -ne 2 ]] ; then
#         echo "must be 2 parameters."
#         exit
#     fi

#     local curr_sec=0
#     local irq_num=$1
#     local irq_affinity=$2
#     echo "Set affinity of IRQ ${irq_num} to ${irq_affinity}."
#     while [ \( "$curr_sec" -lt $MAX_WAIT_TIME \) ]; do

#         if [ -f "/proc/irq/${irq_num}/smp_affinity_list" ]; then
#             echo $ROBOX_PASS | sudo -S sh -c "echo ${irq_affinity} > /proc/irq/${irq_num}/smp_affinity_list"
#             echo "Success: `cat /proc/irq/${irq_num}/smp_affinity_list`"
#             break
#         else
#             echo "/proc/irq/${irq_num}/smp_affinity_list not exist, wait: $curr_sec"
#         fi

#         # Sleep and get ready for next iteration
#         ((curr_sec++))
#         sleep 1
#     done

# }
# #Core 0
# LIDAR_PORT_AFFINITY_CORES='0'
# TOF_BOTTOM_PORT_AFFINITY_CORES='0'

# #Core 1
# RGB_PORT_AFFINITY_CORES='1'
# GROUND_PORT_AFFINITY_CORES='1'

# #Core 2
# TILT_PORT_AFFINITY_CORES='2'

# #Core 3
# GPU_PORT1_AFFINITY_CORES='3'
# GPU_PORT2_AFFINITY_CORES='3'

# #Core 4
# PBLED_LUCKYSTAR_DEPTH_CAM_PORT_AFFINITY_CORES='4'

# #Core 5
# MOTHERBOARD_PORT_AFFINITY_CORES='5'

# if [ `uname -r` = "4.4.52" ]; then
# MOTHERBOARD_IRQ_NUM='41'
# RGB_IRQ_NUM='233'
# GPU_IRQ1_NUM='56'
# GPU_IRQ2_NUM='57'
# LIDAR_IRQ_NUM='36'
# TILT_IRQ_NUM='37'
# TOF_BOTTOM_IRQ_NUM='39'
# GROUND_IRQ_NUM='27'
# PBLED_LUCKYSTAR_DEPTH_CAM_IRQ_NUM='29'
# else
# MOTHERBOARD_IRQ_NUM='37'
# RGB_IRQ_NUM='234'
# GPU_IRQ1_NUM='53'
# GPU_IRQ2_NUM='54'
# LIDAR_IRQ_NUM='33'
# TILT_IRQ_NUM='34'
# TOF_BOTTOM_IRQ_NUM='35'
# GROUND_IRQ_NUM='27'
# PBLED_LUCKYSTAR_DEPTH_CAM_IRQ_NUM='29'
# fi

# set_irq_affinity $MOTHERBOARD_IRQ_NUM $MOTHERBOARD_PORT_AFFINITY_CORES
# set_irq_affinity $RGB_IRQ_NUM $RGB_PORT_AFFINITY_CORES
# set_irq_affinity $GPU_IRQ1_NUM $GPU_PORT1_AFFINITY_CORES
# set_irq_affinity $GPU_IRQ2_NUM $GPU_PORT2_AFFINITY_CORES
# set_irq_affinity $LIDAR_IRQ_NUM $LIDAR_PORT_AFFINITY_CORES
# set_irq_affinity $TILT_IRQ_NUM $TILT_PORT_AFFINITY_CORES
# set_irq_affinity $TOF_BOTTOM_IRQ_NUM $TOF_BOTTOM_PORT_AFFINITY_CORES
# set_irq_affinity $GROUND_IRQ_NUM $GROUND_PORT_AFFINITY_CORES
# set_irq_affinity $PBLED_LUCKYSTAR_DEPTH_CAM_IRQ_NUM $PBLED_LUCKYSTAR_DEPTH_CAM_PORT_AFFINITY_CORES
