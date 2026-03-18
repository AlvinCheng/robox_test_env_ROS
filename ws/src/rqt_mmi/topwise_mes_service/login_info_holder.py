#!/usr/bin/env python
# -*- coding:utf-8 -*-

import sys
import os
import time
import mmap
from jsonmmap import ObjectMmap

def is_linux_os():
    return (len(sys.platform) >= 5 and sys.platform[:5] == 'linux')

def main():
    if is_linux_os():
        if not os.path.isfile('/var/log/login_info_holder'):
            f = open('/var/log/login_info_holder', 'w')
            f.seek(1024*1024)
            f.write('\x00')
            f.close()
        mm = ObjectMmap(os.open('/var/log/login_info_holder', os.O_RDWR),1024*1024, flags=mmap.MAP_SHARED, prot=mmap.PROT_READ|mmap.PROT_WRITE)
    else:
        mm = ObjectMmap(-1, 1024*1024, access=mmap.ACCESS_WRITE, tagname='login_info_holder')

    while True:
        time.sleep(10)


if __name__ == '__main__':
    main()
