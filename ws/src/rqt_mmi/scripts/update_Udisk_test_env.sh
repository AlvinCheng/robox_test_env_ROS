#!~ /bin/bash
SOURCE_FILE_DIR=/home/ninetripod/workspace/Robox/
TARGET_CPMPRESS_FILE_NAME=Robox.tar.gz
FLEX_SERVER_PATH="/mnt/FactoryShare/latest_robox/ros_test_env/latest/Robox/"


#mount
echo 'Algo!@Robo#$01%10^18' | sudo -S service network-manager restart
sleep 3
#echo 'Algo!@Robo#$01%10^18' | sudo -S sudo mount -a
sleep 3
if [ -d ${FLEX_SERVER_PATH} ];then
   rsync -Pavz ${FLEX_SERVER_PATH} ${SOURCE_FILE_DIR}
else
   echo "mount the service or network fail"
   exit
fi


#compress
tar -czvf $TARGET_CPMPRESS_FILE_NAME $SOURCE_FILE_DIR
sync
md5Value=`md5sum $TARGET_CPMPRESS_FILE_NAME | cut -d ' ' -f 1`
sleep 1
mv $TARGET_CPMPRESS_FILE_NAME "$md5Value"_"$TARGET_CPMPRESS_FILE_NAME"
