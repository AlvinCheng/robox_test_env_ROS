#/usr/bin/env bash

var=$(python /home/$USER/workspace/Robox/ROS/ws/res/zmq_framework_debug/zmq_collect_topics.py)
alias zmq-pub="python $HOME/workspace/Robox/ROS/ws/res/zmq_framework_debug/zmq_pub.py"
_zmq_pub_completions() {

  if [ "${#COMP_WORDS[@]}" -ge "5" ]; then
    return
  fi

  COMPREPLY=()
  COMPREPLY=($(compgen -W "$var" -- "${COMP_WORDS[1]}"))
  local cur=${COMP_WORDS[COMP_CWORD]}
  local TOPICS=($var)
  declare -A MSG
  filename_topic_to_msg="$HOME/workspace/Robox/ROS/ws/res/zmq_framework_debug/topic_to_msg"
  readarray -t lines <"$filename_topic_to_msg"
  for line in "${lines[@]}"; do
    key=${line%%=*}
    value=${line#*=}
    MSG[$key]=$value
  done

  declare -A MSG_STR
  filename_msg_to_string="$HOME/workspace/Robox/ROS/ws/res/zmq_framework_debug/msg_to_string"
  readarray -t lines <"$filename_msg_to_string"
  for line in "${lines[@]}"; do
    key=${line%%=*}
    value=${line#*=}
    MSG_STR[$key]=$value
  done

  if [ ${MSG[$3]+1} ]; then
    COMPREPLY=()
    COMPREPLY=($(compgen -W "${MSG[$3]}" -- $cur))
  elif [[ "${MSG[*]}" == *"$3"* ]]; then
    COMPREPLY=()
    COMPREPLY="\"${MSG_STR[$3]}\""
  fi

}

complete -F _zmq_pub_completions zmq-pub
