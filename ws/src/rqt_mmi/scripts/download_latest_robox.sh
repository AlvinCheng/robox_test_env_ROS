#!/bin/bash

if [ -z ${1+x} ]; then
    "No latest_robox folder specified, exist"
    sleep 10
    exit
fi
SERVER_FRAMEWORK_FOLDER=${1}

echo "================"
echo "Start downloading latest robox."
if [ ! -d "${SERVER_FRAMEWORK_FOLDER}" ]; then
    echo "NO such folder - ${SERVER_FRAMEWORK_FOLDER}, exit in 10s."
    sleep 10
    exit
fi

# get file in folder
FILE_COUNT=1
FRAMEWORK_MD5="b5e00761dcaf3704331710fae44c1682"
FRAMEWORK_FILE_NAME="b5e00761dcaf3704331710fae44c1682_0.8-180_robox.tar.gz"
for filename in "${SERVER_FRAMEWORK_FOLDER}"/*; do
    if [ "${FILE_COUNT}" -eq "1" ]; then
        # only execute this once
        FRAMEWORK_FILE_NAME=$(basename "$filename")
        FRAMEWORK_MD5=`echo ${FRAMEWORK_FILE_NAME}|cut -d '_' -f 1`
        echo ${FRAMEWORK_FILE_NAME}
        echo ${FRAMEWORK_MD5}
        FILE_COUNT=2
    else
        echo "Too many files in folder, exit in 10s!"
        sleep 10
        exit
    fi
done

echo
# check the md5sum here
cd /tmp/
md5_result=`md5sum ${FRAMEWORK_FILE_NAME}|cut -d ' ' -f1`
if [ "${md5_result}" = "${FRAMEWORK_MD5}" ]; then
    echo "MD5SUM check successfully. no need to download."
    sleep 3
    exit
else
    echo "MD5SUM check failed, download again."
    
fi

echo "Copy robox framework."

rsync -Pv ${SERVER_FRAMEWORK_FOLDER}/${FRAMEWORK_FILE_NAME} /tmp/