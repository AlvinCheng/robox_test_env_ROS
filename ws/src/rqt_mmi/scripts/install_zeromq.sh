#!/bin/bash

export ZMQ_VERSION=4.2.5
export PREFIX=${PREFIX:-/usr/local}
export PYZMQ=${PYZMQ:-pyzmq}


SCRIPT_PATH=`dirname "$(realpath $0)"`
echo ${SCRIPT_PATH}

PASSWORD="Algo!@Robo#\$01%10^18"

echo $PASSWORD | sudo -S apt-get remove python-zmq -y
set -ex
echo "installing libzmq to $PREFIX"

rsync -avPz ${SCRIPT_PATH}/zeromq-4.2.5.tar.gz /tmp/
sync
cd /tmp/
tar xzvf zeromq-4.2.5.tar.gz
sync
cd zeromq-4.2.5
./configure --prefix=${PREFIX} --enable-drafts
echo $PASSWORD | sudo -S make install

# install pyzmq with drafts enabled
# --install-option disables installing pyzmq from wheels,
# which do not have draft support

echo "installing ${PYZMQ}"
echo $PASSWORD | sudo -S pip install -v --pre ${PYZMQ} \
  --install-option=--enable-drafts \
  --install-option=--zmq=${PREFIX}

cat << END | python
import sys
import zmq
print('python: %s' % sys.executable)
print(sys.version)
print('pyzmq-%s' % zmq.__version__)
print('libzmq-%s' % zmq.zmq_version())
print('Draft API available: %s' % zmq.DRAFT_API)
END
sleep 0.5
echo "Deleting the files"
cd ..
rm -rfv "./zeromq-${ZMQ_VERSION}"
rm -rfv libzmq.tar.gz
rm -rfv  zeromq-4.2.5.tar.gz
rm -rfv  zeromq-4.2.5
