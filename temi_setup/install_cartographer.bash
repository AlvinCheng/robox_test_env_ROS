#!/bin/bash


ROBOX_PASS='Algo!@Robo#$01%10^18'

if [ -f /usr/lib/aarch64-linux-gnu/libgrpc.so.6 ];then 
    # file exists
    if [ -s /usr/lib/aarch64-linux-gnu/libgrpc.so.6 ];then
        # file size not zero
        echo "The carto files exist"; 
        exit;
    else
        # file size is zero
        echo $ROBOX_PASS | sudo -S rm /usr/lib/aarch64-linux-gnu/libgrpc.so.6
    fi
fi



echo "Installing Cartographer"
SCRIPT_DIR=$( cd -- "$( dirname -- "${BASH_SOURCE[0]}" )" &> /dev/null && pwd )
echo $ROBOX_PASS | sudo -S rsync -a ${SCRIPT_DIR}/cartographer_libs/libglog.so.0 	    /usr/lib/aarch64-linux-gnu/
echo $ROBOX_PASS | sudo -S rsync -a ${SCRIPT_DIR}/cartographer_libs/libgflags.so.2 	    /usr/lib/aarch64-linux-gnu/
echo $ROBOX_PASS | sudo -S rsync -a ${SCRIPT_DIR}/cartographer_libs/libamd.so.2.4.1 	    /usr/lib/aarch64-linux-gnu/
echo $ROBOX_PASS | sudo -S rsync -a ${SCRIPT_DIR}/cartographer_libs/libcxsparse.so.3.1.4  /usr/lib/aarch64-linux-gnu/
echo $ROBOX_PASS | sudo -S rsync -a ${SCRIPT_DIR}/cartographer_libs/libcholmod.so.3.0.6   /usr/lib/aarch64-linux-gnu/
echo $ROBOX_PASS | sudo -S rsync -a ${SCRIPT_DIR}/cartographer_libs/libcamd.so.2.4.1 	    /usr/lib/aarch64-linux-gnu/
echo $ROBOX_PASS | sudo -S rsync -a ${SCRIPT_DIR}/cartographer_libs/libccolamd.so.2.9.1   /usr/lib/aarch64-linux-gnu/

# anders added for grpc support
echo $ROBOX_PASS | sudo -S rsync -a ${SCRIPT_DIR}/cartographer_libs/libgrpc++.so.1   /usr/lib/aarch64-linux-gnu/
echo $ROBOX_PASS | sudo -S rsync -a ${SCRIPT_DIR}/cartographer_libs/libgrpc.so.6   /usr/lib/aarch64-linux-gnu/
sync
echo "Finished Installing Cartographer"



