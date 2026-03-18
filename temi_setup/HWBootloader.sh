#!/bin/bash
logFile="HWBootloader_log.txt"

############################################################
# STM32 flasher script for uploading bin files with checksum 
# 
#
# by: Sergey Michelson 09/01/18 version 7
# 
############################################################
usage="
Kill Robox before usage
sudo $(basename "$0") [-h] [-b board type] [-u file path & name] -- STM32 Flasher Script -Version-7 by Sergey.M Embedded team
where:
-h  show this help text.
-u  upload firmware from bin file - add path and name.  
-b  board type (head, bootloaderh, tilt, tof, motherboard).
"

[[ $EUID -ne 0 ]] && echo "This script must be run as root." >> $logFile && echo "$usage" && exit 1

############# defines ######################################

FAILED=1
SUCCESS=0

USER_INPUT=$FAILED
USER_BOARD_INPUT=$FAILED
BOOT_MODE_STATUS=$FAILED
EXIT_STATE=$FAILED


TILT_MIN_FILE_SIZE=70000
MOTHERBOARD_MIN_FILE_SIZE=65000 
HEAD_MIN_FILE_SIZE=80000
HEAD_BOOTLOADER_FILE_SIZE=524288
TOF_MIN_FILE_SIZE=70000


DELIT_TILT_CMD='\xA6\x00\x05\x10\x00\x00\x45'
DELIT_MOTHERBOARD_CMD='\xA5\x5A\xA6\x00\x05\x10\x00\x00\x46'
DELIT_HEAD_CMD='\xA5\x00\x05\x10\x00\x00\x46'
DELIT_HEAD_BOOTLOADER_CMD='\xA5\x00\x06\x10\x00\x00\x45'
DELIT_TOF_CMD='\xA5\x00\x05\x10\x00\x00\x46'


###########################################################

while getopts ':hb:u:' option; do
case "$option" in
h) echo "$usage"
exit 1
;;
u)
USER_INPUT=$OPTARG
;;
b)
USER_BOARD_INPUT=$OPTARG
;;
:) printf "
missing argument for -%s\n" "$OPTARG" >&2
echo "$usage" >&2
echo "$usage" >> $logFile
exit 1
;;
   \?) printf "
		illegal option: -%s\n" "$OPTARG" >&2
       echo "$usage" >&2
       echo "$usage" >> $logFile
       exit 1
       ;;
  esac
done

if [ $OPTIND -eq 1 ]; 
then 
	echo "
No options were passed";
	echo "$usage" >&2;
        echo "$usage" >> $logFile 
	 exit 1; 
fi
shift $((OPTIND - 1))

if [[ $USER_INPUT  != *"bin"* ]]; 
then 
	echo "
No bin file path were passed";
	echo "$usage" >&2; 
        echo "$usage" >> $logFile
	exit 1; 
fi

FILE=${USER_INPUT}

actualsize=$(wc -c <"$USER_INPUT")


USER_BOARD_INPUT="${USER_BOARD_INPUT,,}"

if [[ $USER_BOARD_INPUT = *"motherboard"* ]]  ; then

	BOARD="motherboard"

	if [[ $actualsize -gt $MOTHERBOARD_MIN_FILE_SIZE ]]  ; then

		echo "Size OK!"
	else

		echo "Wrong file size " ;
		echo " - Input file are: "$FILE "actual size: "$actualsize" nedded: "$MOTHERBOARD_MIN_FILE_SIZE 
		echo " - Input file are: "$FILE "actual size: "$actualsize >> $logFile
		exit 1; 

	fi

elif [[ $USER_BOARD_INPUT = *"tilt"* ]] ; then

	BOARD="tilt"
	if [[ $actualsize -gt $TILT_MIN_FILE_SIZE ]]  ; then

		echo "Size OK!"
	else

		echo "Wrong file size " ;
		echo " - Input file are: "$FILE "actual size: "$actualsize" nedded: " $TILT_MIN_FILE_SIZE 
		echo " - Input file are: "$FILE "actual size: "$actualsize >> $logFile
		exit 1; 

	fi

elif [[ $USER_BOARD_INPUT = *"head"* ]]; then

	if [[ $actualsize -eq $HEAD_BOOTLOADER_FILE_SIZE ]]  ; then

		echo "Size OK! will update full HEAD flash version... there will be reset to Tablet"
		BOARD="bootloaderh"

	elif [[ $actualsize -gt $HEAD_MIN_FILE_SIZE ]]  ; then

		echo "Size OK!"
		BOARD="head"
	else

		echo "Wrong file size " ;
		echo " - Input file are: "$FILE "actual size: "$actualsize" nedded: " $HEAD_MIN_FILE_SIZE "for OTA"
		echo " - Input file are: "$FILE "actual size: "$actualsize" nedded: " $HEAD_BOOTLOADER_FILE_SIZE "for FULL FLASH update"
		echo " - Input file are: "$FILE "actual size: "$actualsize >> $logFile
		exit 1; 

	fi



elif [[ $USER_BOARD_INPUT = *"tof"* ]] ; then

	BOARD="tof"
		if [[ $actualsize -gt $TOF_MIN_FILE_SIZE ]]  ; then

		echo "Size OK!"
	else

		echo "Wrong file size " ;
		echo " - Input file are: "$FILE "actual size: "$actualsize" nedded: " $TOF_MIN_FILE_SIZE 
		echo " - Input file are: "$FILE "actual size: "$actualsize >> $logFile
		exit 1; 
	fi

else

	echo "No board type were passed " ;
	echo "$usage" >&2; 
	echo "$usage" >> $logFile
	exit 1; 

fi


######### check if needed applications avalible at the system.#####################



echo " - Checking existanse of application..."
echo " - Checking existanse of application..." >> $logFile


command -v stm32flash >/dev/null 2>&1 || { sh ./BootLoader_install.sh stm32flash
if [ $? -eq $FAILED ]#
then
echo >&2 " - The script required stm32flash installed. Install from: https://sourceforge.net/#projects/stm32flash/"; echo " - No application STM32FLASH" >> $logFile ;exit 1;
fi
}
echo " - stm32flash - Installed!"


command -v dfu-util >/dev/null 2>&1 || { sh ./BootLoader_install.sh dfu-util
if [ $? -eq $FAILED ]
then
echo >&2 " - The script required dfu_util installed. Installation: git clone git://git.code.sf.net/p/dfu-util/dfu-util installstion according INSTALL txt "; echo " - No application STM32FLASH" >> $logFile ;exit 1;
fi
}
echo " - dfu-util - Installed!"

#####################################################################################


######### check if the boards in bootloader mode ####################################

check_bootloader(){

	echo " - Searching for device with bootloader mode..."


	case $BOARD in
		"bootloaderh" )head_command_output=$(lsusb)

				if [ `echo $head_command_output | grep -c "DFU" ` -gt 0 ]
				then
					echo " - Head USB-DFU boot loader device found!"
					echo " - Head USB-DFU boot loader device found!" >> $logFile
					BOOT_MODE_STATUS=$SUCCESS	
				fi;;  

		"motherboard" ) sudo stty -F /dev/ttyS4 115200
                                motherboard_command_output=$(stm32flash -b 115200 /dev/ttyS4)

				if [ `echo $motherboard_command_output | grep -c "F303xB(C)" ` -gt 0 ]
						then
	                    	echo " - Motherboard serial boot loader device found!"
				echo "- Motherboard serial boot loader device found!" >> $logFile
	                    	BOOT_MODE_STATUS=$SUCCESS	
						fi;; 
	

		"tilt" )	tilt_command_output=$(stm32flash -b 115200 /dev/AudioAndTilt)


				if [ `echo $tilt_command_output | grep -c "F303xB(C)" ` -gt 0 ]
					then
	                	echo " - Tilt serial boot loader device found!"
				echo "- Tilt serial boot loader device found!" >> $logFile 
	                	BOOT_MODE_STATUS=$SUCCESS	
					fi;; 
				
		"head" )	head_command_output=$(lsusb)

				if [ `echo $head_command_output | grep -c "DFU" ` -gt 0 ]
				then
					echo " - Head USB-DFU boot loader device found!"
					echo " - Head USB-DFU boot loader device found!" >> $logFile
					BOOT_MODE_STATUS=$SUCCESS	
				fi;; 

		"tof" )	tof_command_output=$(stm32flash -b 115200 /dev/ttyS3)


				if [ `echo $tof_command_output | grep -c "STM32F401xB(C)" ` -gt 0 ]
				then
	                		echo " - TOF serial boot loader device found!"
					        echo "- TOF serial boot loader device found!" >> $logFile 
	                		BOOT_MODE_STATUS=$SUCCESS	
				fi;; 


	esac	



}

connecting_delay()
{
	echo " 6sec delay for connecting to the boot loader." >> $logFile
	sleep 1 
	printf " - connecting to the boot loader."
	sleep 1
	printf "\r - connecting to the boot loader.."
	sleep 1
	printf "\r - connecting to the boot loader..."
	sleep 1
	printf "\r - connecting to the boot loader...."
	sleep 1
	printf "\r - connecting to the boot loader....."
	sleep 1
	printf "\r - connecting to the boot loader......\n"

}


check_bootloader


if [ "$BOOT_MODE_STATUS" -eq "$FAILED" ]
then
	
		echo " - "$BOARD" not in boot loader mode, sending erase command..."
		echo " - "$BOARD" not in boot loader mode, sending erase command..." >> $logFile
	
		case $BOARD in
			"bootloaderh" )	 	sudo stty -F /dev/PBled 115200
									echo -ne $DELIT_HEAD_BOOTLOADER_CMD > /dev/PBled;; 

			"motherboard" )  	sudo stty -F /dev/ttyS4 230400
						echo -ne $DELIT_MOTHERBOARD_CMD > /dev/ttyS4;;

			"tilt" )	 	sudo stty -F /dev/AudioAndTilt 115200
						echo -ne $DELIT_TILT_CMD > /dev/AudioAndTilt;; 
				
			"head" )	 	sudo stty -F /dev/PBled 115200
						echo -ne $DELIT_HEAD_CMD > /dev/PBled;; 


			"tof" )	 		sudo stty -F /dev/ttyS3 115200
						echo -ne $DELIT_TOF_CMD > /dev/ttyS3;; 

		esac		
		sleep 2
		check_bootloader

fi


if [ "$BOOT_MODE_STATUS" -eq "$FAILED" ]
then

	echo " - "$BOARD" failed enter to boot loader mode"
	echo " - "$BOARD" failed enter to boot loader mode" >> $logFile
	exit 1;
	
fi


# print the full path of the input file and the outputed one.
INPUT=$FILE
echo " - Input file are: "$INPUT
echo " - Input file are: "$INPUT >> $logFile

connecting_delay 



 	echo " - Trying to download new firmware to the "$BOARD" board..."
	echo " - Trying to download new firmware to the "$BOARD" board..." >> $logFile

	
	case $BOARD in
		"bootloaderh" ) dfu-util -a 0 -s 0x08000000:leave -D $INPUT;; 

		"motherboard" )  stm32flash -b 115200 -e 117 -v -w $INPUT -s 10 -g 0x08005800 /dev/ttyS4;; 

		"tilt" )	 stm32flash -b 115200 -e 117 -v -w $INPUT -s 10 -g 0x08005800 /dev/AudioAndTilt;; 
				
		"head" )	 dfu-util -a 0 -s 0x0800C000:leave -D $INPUT;; 

		
		"tof" )	 	 stm32flash -b 115200 -e 5 -v -w $INPUT -s 1 -g 0x08008000 /dev/ttyS3;;

	esac	
 
 	if [ $? -ne $FAILED ]
	then
		echo " - Firmware downloaded successfuly - starting $BOARD node"
		echo " - Firmware downloaded successfuly - starting $BOARD node" >> $logFile
		exit 0;
	else
		echo " - FAILED to download firmware!!! - Reset the board and try again"	
		echo  " - FAILED to download firmware!!! - Reset the board and try again" >> $logFile
		exit 1;
	fi
 



