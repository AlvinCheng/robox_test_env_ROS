#!/bin/bash

# run this script with the country code as argument 1
# example: sh update_ccode.sh CN

# find the country code
if [ -z "$1" ]; then
	echo "\nERROR: No 'country code' argument was supplied."
	echo "Example: sh fix_ccode.sh CN"
	country_code="US"
else
	country_code=$1
	country_code=$(echo $1 | tr '[:lower:]' '[:upper:]')
fi

SCRIPT_DIR=$( cd -- "$( dirname -- "${BASH_SOURCE[0]}" )" &> /dev/null && pwd )
CCODE_FILE="${SCRIPT_DIR}/all_ccodes.txt"
while IFS= read -r line
do
  line_country=`echo $line | cut -d' ' -f1`
  if [ "$country_code" = "$line_country" ]; then
  	country_num=`echo $line | cut -d' ' -f2`
	echo "found: $country_num"
	
	# create a tmp file with the correct name
	tmp_file_name="config.txt"
	echo "ccode=${country_code}" > ${tmp_file_name}
	echo "regrev=${country_num}" >> ${tmp_file_name}
	
	echo "\nUpdating..."
	sync

	# Remount the /system
	adb remount 

	# Push the config file
	adb push $tmp_file_name /system/etc/firmware/

	# Reboot tablet
	# adb reboot

	# TODO: Test if the update was successful?
	# After reboot, in the log (adb shell dmesg) you can see:
	# “Country code: US (US/1)” which is corresponding to the info in config.txt.
	# adb shell cat /system/etc/firmware/config.txt


	rm $tmp_file_name
	echo "\nDONE!\n"

	exit
  else
    echo "not found yet."
  fi
done < "$CCODE_FILE"

echo "Config file for <$country_code> was not found in all_codes...."
