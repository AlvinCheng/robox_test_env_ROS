#!/bin/sh

#log top output during boot to file every boot!

now=`date '+%m_%d_%Y__%H_%M_%S'`;
LOGS_FOLDER="/home/$USER/logs"
TOP_LOG_FOLDER="/home/$USER/logs/cpu"
TOP_FILE_PATH="$TOP_LOG_FOLDER/cpu_log__$now.log"

echo "\n\nRun Log CPU script - $TOP_FILE_PATH\n"

if [ ! -d "$LOGS_FOLDER" ]; then
    mkdir $LOGS_FOLDER
fi


if [ ! -d "$TOP_LOG_FOLDER" ]; then
    mkdir $TOP_LOG_FOLDER
fi


delay=2
run_duration="$1"

if [ -z "$run_duration" ]
  then echo "Modifying iterations"
  run_duration="60"
fi

echo "run duration: $run_duration minutes"


iterations="$(($run_duration*60/$delay))"


echo "running for $run_duration minutes"
echo "iterations: $iterations , delay: $delay\n\n\n"

top -b -n $iterations -d $delay -w200 | grep 'load average' -A 20 | tee $TOP_FILE_PATH &
