#!/usr/bin/env python

import json
import sys
import os

def main():
    if len(sys.argv) > 1:
        target_file = sys.argv[1]
        print("json file {}".format(target_file))
        with open(target_file, 'r') as load_f:
            load_dict = json.load(load_f)
            #print(load_dict['_id'])
            payloads = load_dict[0]['payloads']
            for item in payloads:
                print("======================")
                packageName = item['packageName']
                md5 = item['md5']
                url = item['url']
                print(item['packageName'])
                print(item['md5'])
                print(item['url'])
                if packageName != "robox":
                    extension = "apk"
                else:
                    extension = ".tar.gz"
                command="axel -n 9 {} -o {}_{}.{}".format(url, packageName, md5, extension)
                os.system(command)
    else:
        print("no json file")

    return

if __name__ == "__main__":

  main()
