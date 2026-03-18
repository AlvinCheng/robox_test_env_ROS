#!/bin/bash

# --- Global Variables ---

declare -r ALIVE_THRESHOLD=100 # consider node valid if it was awake for this period of time
declare -r MAX_WAIT_TIME=120  # max time to wait until nodes reach ALIVE_THRESHOLD

declare -r RUN_SUCCESS=1
declare -r RUN_FAILURE=2

ROBOX_PASS='Algo!@Robo#$01%10^18'

HOME_FOLDER="${HOME}"
WS_DIRECTORY="${HOME_FOLDER}/workspace"
CURRENT_ROBOX_BACKUP_FOLDER_PATH="${HOME_FOLDER}/robox_backup"

# At the beginning of the run - remove notifier file
clear_settings() {
    rm -fv ${HOME_FOLDER}/Desktop/Robox_OK.txt
    rm -fv ${HOME_FOLDER}/Desktop/RevertVersion.txt
}

# Function checks whether we should stop our run

# Function checks whether pbledmic and command parser are running successfully.
check_node_alive() {
    local secs_alive=0
    local is_alive_cp=0

    local curr_sec=0

    local ret_value=${RUN_FAILURE}

    # perform check for (max wait time) secs
    while [ \( "$curr_sec" -lt $MAX_WAIT_TIME \) ]; do
        # calc help variables
        is_alive_cp=$(ps uaxw | grep command_parser_node | grep -v grep | wc -l)

        if [ "$is_alive_cp" -ne "0" ]; then
            echo "secs alive: $secs_alive"
            ((secs_alive++))
            # if nodes are alive for long enough, break from this loop
            if [ "$secs_alive" -ge $ALIVE_THRESHOLD ]; then
                ret_value=${RUN_SUCCESS}
                break
            fi
        else
            echo "restarting timer cp: $curr_sec"
            secs_avlive=0
        fi

        # Sleep and get ready for next iteration
        ((curr_sec++))
        sleep 1
    done

    return "$ret_value"
}

# replace command parser and adb with default backup
replace_with_backups() {
    if [ -d $CURRENT_ROBOX_BACKUP_FOLDER_PATH ]; then
        # Make sure the permissions and owners are good
        echo $ROBOX_PASS | sudo -S chmod -R 775 $CURRENT_ROBOX_BACKUP_FOLDER_PATH
        echo $ROBOX_PASS | sudo -S chown -R ${USER}:${USER} $CURRENT_ROBOX_BACKUP_FOLDER_PATH

        # Replace devel
        rsync -az --delete $CURRENT_ROBOX_BACKUP_FOLDER_PATH/ $WS_DIRECTORY
        sync
    fi
}

# create backup - called if everything worked properly
create_backup() {
    # Make sure you have a backup folder
    if [ -d $CURRENT_ROBOX_BACKUP_FOLDER_PATH ]; then
        echo "backup folder ok"
    else
        # There is no backup directory, should create it and fill in data
        mkdir $CURRENT_ROBOX_BACKUP_FOLDER_PATH
        # devel
        rsync -az --delete $WS_DIRECTORY/ $CURRENT_ROBOX_BACKUP_FOLDER_PATH
        sync
    fi
}

main() {
    # clear settings from last boot
    clear_settings
    #export_cpu_mem_log

    echo "Checking for command parser node..."
    # if we should replace nodes
    check_node_alive
    retval=$?
    echo "Ret Val $retval"
    if [ "$retval" == $RUN_FAILURE ]; then
        echo "Boot Error! Replace with backups..."
        replace_with_backups
        exit 1
    else
        echo "Boot OK :) Creating backups..."
        create_backup
        exit 0
    fi
}

main
