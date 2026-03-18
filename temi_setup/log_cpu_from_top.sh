#!/bin/sh

#log top output during boot to file every boot!

top_log_folder="$1"
top_file_path="$2"

if [ ! -d "$top_log_folder" ]; then
    mkdir $top_log_folder
fi

top -b -d 2 -n 60 -w 100 | grep 'load average' -A 23 | tee $top_file_path


