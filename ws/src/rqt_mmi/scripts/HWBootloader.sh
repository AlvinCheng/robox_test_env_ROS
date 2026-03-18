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

NEED_UPDATE_TOF_BOOT=0
TOF_HW_BURN_TRIES=15

TOF_TEMP=$FAILED
TOF_BOOT=$FAILED
USER_INPUT=$FAILED
USER_BOARD_INPUT=$FAILED
BOOT_MODE_STATUS=$FAILED
EXIT_STATE=$FAILED

TILT_MIN_FILE_SIZE=70000
MOTHERBOARD_MIN_FILE_SIZE=65000 
HEAD_MIN_FILE_SIZE=80000
HEAD_BOOTLOADER_FILE_SIZE=524288
TOF_MIN_FILE_SIZE=70000
TOF_BOOT_MIN_FILE_SIZE=16000

DELIT_TILT_CMD='\xA6\x0\x010\x05\x10\x00\x00\x45'
DELIT_MOTHERBOARD_CMD='\xA5\x5A\xA6\x00\x05\x10\x00\x00\x46'
DELIT_HEAD_CMD='\xA5\x00\x05\x10\x00\x00\x46'
DELIT_HEAD_BOOTLOADER_CMD='\xA5\x00\x06\x10\x00\x00\x45'
DELIT_TOF_CMD='\xA5\x00\x05\x10\x00\x00\x46'

DELIT_TOF_GET_VER='\xA5\x00\x01\x00\x00\x00\x5A'
DELIT_TOF_KEEP_ALIVE='\xA5\x00\x04\x00\x00\x00\x57'
###########################################################

function check_cmdline_param()
{
    while getopts ':hb:u:t:B:' option; do
        case "$option" in
            h) echo "$usage"; exit 1 ;;
            u) USER_INPUT=$OPTARG ;;
            t) TOF_TEMP=$OPTARG ;;
            B) TOF_BOOT=$OPTARG ;;
            b) USER_BOARD_INPUT=$OPTARG ;;
            :) 
                printf "missing argument for -%s\n" "$OPTARG" >&2
                echo "$usage" >&2
                echo "$usage" >> $logFile
                exit 1
                ;;
            \?) 
                printf "illegal option: -%s\n" "$OPTARG" >&2
                echo "$usage" >&2
                echo "$usage" >> $logFile
                exit 1
                ;;
        esac
    done

    if [ $OPTIND -eq 1 ]; 
    then 
        echo "No options were passed";
        echo "$usage" >&2;
        echo "$usage" >> $logFile 
        exit 1; 
    fi
    shift $((OPTIND - 1))

    if [[ $USER_INPUT != *"bin"* ]]; 
    then 
        echo "No bin file path were passed";
        echo "$usage" >&2; 
        echo "$usage" >> $logFile
        exit 1; 
    fi

    if [ -f "$TOF_TEMP" ] && [ -f "$TOF_TEMP" ]; then
        NEED_UPDATE_TOF_BOOT=1
    fi

}

function check_file_size() 
{
    FILE=${USER_INPUT}
    actualsize=$(wc -c < "$USER_INPUT")
    USER_BOARD_INPUT="${USER_BOARD_INPUT,,}"

    local filsiz
    local flag=0

    if [[ $USER_BOARD_INPUT = *"motherboard"* ]]; then

        BOARD="motherboard"
        if [[ $actualsize -le $MOTHERBOARD_MIN_FILE_SIZE ]]; then
            flag=1
            filsiz=$MOTHERBOARD_MIN_FILE_SIZE
        fi

    elif [[ $USER_BOARD_INPUT = *"tilt"* ]]; then

        BOARD="tilt"
        if [[ $actualsize -le $TILT_MIN_FILE_SIZE ]]; then
            flag=1
            filsiz=$TILT_MIN_FILE_SIZE
        fi

    elif [[ $USER_BOARD_INPUT = *"head"* ]]; then

        if [[ $actualsize -eq $HEAD_BOOTLOADER_FILE_SIZE ]]; then
            echo "Size OK, will update full HEAD flash version... there will be reset to Tablet"
            BOARD="bootloaderh"

        elif [[ $actualsize -gt $HEAD_MIN_FILE_SIZE ]]; then
            echo "Size OK!"
            BOARD="head"
        else
            echo "Wrong file size " ;
            echo " - Input file are: "$FILE "actual size: "$actualsize" nedded: " $HEAD_MIN_FILE_SIZE "for OTA"
            echo " - Input file are: "$FILE "actual size: "$actualsize" nedded: " $HEAD_BOOTLOADER_FILE_SIZE "for FULL FLASH update"
            echo " - Input file are: "$FILE "actual size: "$actualsize >> $logFile
            exit 1;
        fi

    elif [[ $USER_BOARD_INPUT = *"tof"* ]]; then

        BOARD="tof"
        if [[ $actualsize -le $TOF_MIN_FILE_SIZE ]]; then
            flag=1
            filsiz=$TOF_MIN_FILE_SIZE
        fi

        if [ $NEED_UPDATE_TOF_BOOT -eq 1 ]; then
            actualsize=$(wc -c < "$TOF_TEMP")
            if [[ $actualsize -le $TOF_BOOT_MIN_FILE_SIZE ]]; then
                flag=1
                filsiz=$TOF_MIN_FILE_SIZE
                FILE=$TOF_TEMP
            fi
            actualsize=$(wc -c < "$TOF_BOOT")
            if [[ $actualsize -le $TOF_BOOT_MIN_FILE_SIZE ]]; then
                flag=1
                filsiz=$TOF_MIN_FILE_SIZE
                FILE=$TOF_BOOT
            fi
        fi

    else
        echo "No board type were passed " ;
        echo "$usage" >&2; 
        echo "$usage" >> $logFile
        exit 1; 
    fi

    if [ 0 -eq $flag ]; then
        echo "Size OK!"
    else
        echo "Wrong file size " ;
        echo " - Input file are: "$FILE "actual size: "$actualsize" nedded: " $filsiz 
        echo " - Input file are: "$FILE "actual size: "$actualsize >> $logFile
        exit 1;
    fi
}


######### check if needed applications avalible at the system.#####################

function check_if_exist_tool()
{
    echo " - Checking existanse of application..."
    echo " - Checking existanse of application..." >> $logFile

    command -v stm32flash >/dev/null 2>&1 || { sh ./BootLoader_install.sh stm32flash
    if [ $? -eq $FAILED ]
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
}

#####################################################################################

######### check if the boards in bootloader mode ####################################

function check_bootloader()
{
    echo " - Searching for device with bootloader mode..."

    case $BOARD in
        "bootloaderh" )
                head_command_output=$(lsusb)
                if [ `echo $head_command_output | grep -c "DFU" ` -gt 0 ]
                then
                    echo "- Head USB-DFU boot loader device found!" | tee -a $logFile
                    BOOT_MODE_STATUS=$SUCCESS    
                fi
                ;;  

        "motherboard" )
                sudo stty -F /dev/ttyS4 115200
                motherboard_command_output=$(stm32flash -b 115200 /dev/ttyS4)
                if [ `echo $motherboard_command_output | grep -c "F303xB(C)" ` -gt 0 ]
                then
                    echo "- Motherboard serial boot loader device found!" | tee -a $logFile
                    BOOT_MODE_STATUS=$SUCCESS    
                fi
                ;; 
    
        "tilt" )
                tilt_command_output=$(stm32flash -b 115200 /dev/ttyS1)
                if [ `echo $tilt_command_output | grep -c "F303xB(C)" ` -gt 0 ]
                then
                    echo "- Tilt serial boot loader device found!" | tee -a $logFile
                    BOOT_MODE_STATUS=$SUCCESS    
                fi
                ;; 
                
        "head" )
                head_command_output=$(lsusb)
                if [ `echo $head_command_output | grep -c "DFU" ` -gt 0 ]
                then
                    echo "- Head USB-DFU boot loader device found!" | tee -a $logFile
                    BOOT_MODE_STATUS=$SUCCESS    
                fi
                ;;

        "tof" )
                tof_command_output=$(stm32flash -b 115200 /dev/ttyS3)
                if [ `echo $tof_command_output | grep -c "STM32F401xB(C)" ` -gt 0 ]
                then
                    echo "- TOF serial boot loader device found!" | tee -a $logFile
                    BOOT_MODE_STATUS=$SUCCESS    
                fi;;
    esac
}

function connecting_delay()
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

function do_check_bootloader()
{
    check_bootloader
    for((i=0;i<$TOF_HW_BURN_TRIES;i++))
    do
	    if [ "$BOOT_MODE_STATUS" -eq "$FAILED" ]; then
	        echo " - "$BOARD" not in boot loader mode, sending erase command..." | tee -a $logFile

	        case $BOARD in
	            "bootloaderh" )
	                sudo stty -F /dev/PBled 115200
	                echo -ne $DELIT_HEAD_BOOTLOADER_CMD > /dev/PBled
	                ;; 

	            "motherboard" )
	                sudo stty -F /dev/ttyS4 230400
	                echo -ne $DELIT_MOTHERBOARD_CMD > /dev/ttyS4
	                ;;
	            "tilt" )
	                sudo stty -F /dev/ttyS1 115200
	                echo -ne $DELIT_TILT_CMD > /dev/ttyS1
	                ;;
	            "head" )
	                sudo stty -F /dev/PBled 115200
	                echo -ne $DELIT_HEAD_CMD > /dev/PBled
	                ;;
	            "tof" )
	                sudo stty -F /dev/ttyS3 115200
	                echo -ne $DELIT_TOF_CMD > /dev/ttyS3
	                ;;
	        esac
	        sleep 5
	        check_bootloader
	    else
	    	break
	    fi
	done

    if [ "$BOOT_MODE_STATUS" -eq "$FAILED" ]; then
        echo " - "$BOARD" failed enter to boot loader mode"
        echo " - "$BOARD" failed enter to boot loader mode" >> $logFile
        exit 1
    fi
}

function do_flash_burn()
{
    # print the full path of the input file and the outputed one.
    INPUT=$FILE
    echo "- Input file are: "$INPUT
    echo "- Input file are: "$INPUT >> $logFile

    connecting_delay

    echo " - Trying to download new firmware to the "$BOARD" board..." | tee -a $logFile

    case $BOARD in
        "bootloaderh" ) dfu-util -a 0 -s 0x08000000:leave -D $INPUT ;; 

        "motherboard" ) stm32flash -b 115200 -e 117 -v -w $INPUT -s 10 -g 0x08005800 /dev/ttyS4 ;;

        "tilt" )        stm32flash -b 115200 -e 117 -v -w $INPUT -s 10 -g 0x08005800 /dev/ttyS1 ;;

        "head" )        dfu-util -a 0 -s 0x0800C000:leave -D $INPUT ;;

        "tof" )
            local flag=0
            local step=0
            echo "==>start to burn tof..."
            if [ $NEED_UPDATE_TOF_BOOT -eq 1 ]; then
                local ver
                get_tof_ver=$(stm32flash -b 115200 /dev/ttyS3)
                for((i=0;i<$TOF_HW_BURN_TRIES;i++))
                do
                    ver=`echo $get_tof_ver | grep "Version"`
                    if [ $? -eq $SUCCESS ]; then
                        break
                    fi
                    sleep 6
                    printf "GET TOF VER ========", $i
                done
                [ -z $ver ] && exit 1
                ver=`echo $ver | grep -o "0[xX][[:xdigit:]]\{2\}" | tr [:upper:] [:lower:]`
                echo "=>the ver is $ver"
                case $ver in
                    "0x10" ) step=2 ;;
                    "0x12" ) step=1 ;;
                    "0x11" ) NEED_UPDATE_TOF_BOOT=0 ;;
                esac
            #elif [ $NEED_UPDATE_TOF_BOOT -eq 2 ]; then
            #    step=2
            fi

            if [ $NEED_UPDATE_TOF_BOOT -ne 0 ]; then
                if [ $step -eq 2 ]; then
                    for((i=0;i<$TOF_HW_BURN_TRIES;i++))
                    do
                        stm32flash -b 115200 -e 2 -v -w $TOF_TEMP -s 1 -g 0x08008000 /dev/ttyS3
                        sleep 2
                        stm32flash -b 115200 /dev/ttyS3 | grep "Version" | grep -o "0x12"
                        if [ $? -eq $SUCCESS ]; then
                            echo "==APP SUCCESS=======", $i
                            flag=1
                            break
                        fi
                        sleep 6
                        printf "APP BURN FAILED========", $i
                    done
                    [ 1 -ne $flag ] && exit 2
                    echo "START NEW BOOT =========="
                    $((step--))
                    sleep 6
                fi

                if [ $step -eq 1 ]; then
                    for((i=0;i<15;i++))
                    do
                        stm32flash -b 115200 -e 2 -v -w $TOF_BOOT -s 0 -n 5 -g 0x08000000 /dev/ttyS3
                        sleep 2
                        stm32flash -b 115200 /dev/ttyS3 | grep "Version" | grep -o "0x11"
                        if [ $? -eq $SUCCESS ]; then
                            echo "NEW BOOT SUCCESS========", $i
                            flag=2
                            break
                        fi
                        sleep 6
                        printf "BOOT BURN FAILED========", $i
                    done
                    [ 2 -ne $flag ] && exit 3
                    $((step--))
                    echo "NEW APP =========="
                    sleep 6
                fi
            fi

            for((i=0;i<$TOF_HW_BURN_TRIES;i++))
            do
                ret=`stm32flash -b 115200 -e 5 -v -w $INPUT -s 1 -g 0x08008000 /dev/ttyS3`
                sleep 2
                if [ `echo $ret|grep "execution" | grep -c "done"` -gt 0 ]; then
                    echo "NEW APP SUCCESS==========", $i
                    flag=3
                    break
                fi
                sleep 6
                printf "NEW APP BURN FAILED========", $i
            done

            test $flag -eq 3
            ;;
    esac
 
    if [ $? -ne $FAILED ]
    then
        echo " - Firmware downloaded successfuly - starting $BOARD node" | tee -a $logFile
        exit 0;
    else
        echo " - FAILED to download firmware!!! - Reset the board and try again" | tee -a $logFile
        exit 1;
    fi
}

function check_version()
{
    if [ $BOARD = "tof" ]; then
        sudo stty -F /dev/ttyS3 115200
	echo -ne $DELIT_TOF_KEEP_ALIVE > /dev/ttyS3
        local ver=`echo -ne $DELIT_TOF_GET_VER > /dev/ttyS3 | grep "version:"`
        ver=`echo $ver | grep -o 'version:\s\+\"[0-9]\+\.[0-9]\+ TOF' | grep -o "[0-9]\+\.[0-9]\+"`
        if [ -z $ver ]; then
            NEED_UPDATE_TOF_BOOT=1
        elif [ "1.1" = $ver ]; then
            NEED_UPDATE_TOF_BOOT=2
        elif [ "1.3" = $ver ]; then
            echo "TOF's firmware is up to date, enjoy!" | tee -a $logFile
            exit 0
        else
            echo "error &&&&"
        fi
    fi
}

function main()
{
    check_cmdline_param $@

    check_file_size

    check_if_exist_tool

    #check_version

    do_check_bootloader
    
    do_flash_burn
}

main $@
	
