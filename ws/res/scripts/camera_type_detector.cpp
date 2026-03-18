#include <unistd.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <termios.h>
#include <sys/ioctl.h>
#include <sys/types.h>
#include <sys/stat.h>

#include <iostream>
#include <sstream>
#include <fstream>
#include <string>
#include <vector>
#include <map>

#define NEW_HEAD_HUB_VENDOR_PRODUCTOR "0424:2514"
#define HEAD_HUB_VENDOR_PRODUCTOR     "0451:8142"
#define GROUND_HUB_VENDOR_PRODUCTOR   "0451:8027"

#define ORBBEC_CAMERA_VENDOR          "2bc5:060e"
#define ORBBEC_CAMERA_VENDOR_DC1      "2bc5:0657"

#define HEAD_INMOTION_CAMERA_VP       "0483:5760"
#define GROUND_INMOTION_CAMERA_VP     "0483:5740"

#define ORBBEC_CAMERA_TYPE 0
#define INMOTION_CAMERA_TYPE 1

#define ORBBEC_CAMERA_FALG            "ORBBEC_CAMERA"
#define INMOTION_CAMERA_FLAG          "INMOTION_CAMERA"
#define HEAD_CAMERA                   "head_camera"
#define GROUND_CAMERA                 "ground_camera"

#ifdef _ENUM_TEST_
#define ORBBEC_ON_HEAD "\
Bus 002 Device 006: ID 2bc5:060e  \n\
Bus 002 Device 005: ID 2bc5:050e"
#define ORBBEC_ON_GROUND "\
Bus 001 Device 006: ID 2bc5:060e  \n\
Bus 001 Device 005: ID 2bc5:050e"
#define INMOTION_ON_HEAD "\
Bus 002 Device 004: ID 0483:5760 STMicroelectronics \n\
Bus 002 Device 003: ID 0483:5740 STMicroelectronics STM32F407"
#define INMOTION_ON_GROUND "\
Bus 001 Device 003: ID 0483:5740 STMicroelectronics STM32F407"
#define WITH_HEAD_HUB "\
Bus 002 Device 002: ID 0451:8142 Texas Instruments, Inc. TUSB8041 4-Port Hub\n\
Bus 002 Device 001: ID 1d6b:0002 Linux Foundation 2.0 root hub"
#define WITH_GROUND_HUB "\
Bus 001 Device 002: ID 0451:8027 Texas Instruments, Inc. \n\
Bus 001 Device 001: ID 1d6b:0002 Linux Foundation 2.0 root hub"

#define OLD_MB_ONLY_HEAD_HUB__ALL_INMOTION \
INMOTION_ON_HEAD "\n" WITH_HEAD_HUB "\n" INMOTION_ON_GROUND
#define OLD_MB_ONLY_HEAD_HUB__HEAD_INMOTION_GROUND_ORBBEC \
INMOTION_ON_HEAD "\n" WITH_HEAD_HUB "\n" ORBBEC_ON_GROUND
#define OLD_MB_ONLY_HEAD_HUB__HEAD_ORBBEC_GROUND_INMOTION \
ORBBEC_ON_HEAD "\n" WITH_HEAD_HUB "\n" INMOTION_ON_GROUND

#define NEW_MB_ONLY_GROUND_HUB__ALL_ORBBEC \
ORBBEC_ON_HEAD "\n" ORBBEC_ON_GROUND "\n" WITH_GROUND_HUB
#define NEW_MB_ONLY_GROUND_HUB__HEAD_INMOTION_GROUND_ORBBEC \
INMOTION_ON_HEAD "\n" ORBBEC_ON_GROUND "\n" WITH_GROUND_HUB
#define NEW_MB_ONLY_GROUND_HUB__HEAD_ORBBEC_GROUND_INMOTION \
ORBBEC_ON_HEAD "\n" INMOTION_ON_GROUND "\n" WITH_GROUND_HUB

#define MB_BOTH_HEAD_GROUND_HUB__ALL_INMOTION \
INMOTION_ON_HEAD "\n" WITH_HEAD_HUB "\n" INMOTION_ON_GROUND "\n" WITH_GROUND_HUB
#define MB_BOTH_HEAD_GROUND_HUB__ALL_ORBBEC \
ORBBEC_ON_HEAD "\n" WITH_HEAD_HUB "\n" ORBBEC_ON_GROUND "\n" WITH_GROUND_HUB
#define MB_BOTH_HEAD_GROUND_HUB__HEAD_INMOTION_GROUND_ORBBEC \
INMOTION_ON_HEAD "\n" WITH_HEAD_HUB "\n" ORBBEC_ON_GROUND "\n" WITH_GROUND_HUB
#define MB_BOTH_HEAD_GROUND_HUB__HEAD_ORBBEC_GROUND_INMOTION \
ORBBEC_ON_HEAD "\n" WITH_HEAD_HUB "\n" INMOTION_ON_GROUND "\n" WITH_GROUND_HUB
#endif

#ifdef _DEBUG_
#define debug std::cout
#else
class Logout : public std::ostream {};
#define debug Logout()
#endif

std::string GetStdoutFromCommand(std::string cmd)
{
  std::string data;
  const int max_buffer = 256;
  char buffer[max_buffer];
  cmd.append(" 2>&1");

  FILE * stream = popen(cmd.c_str(), "r");
  if (stream) {
    while (!feof(stream))
      if (fgets(buffer, max_buffer, stream) != NULL) data.append(buffer);
        pclose(stream);
  }
  return data;
}

void string_split(const char *delim, const std::string input, std::vector<std::string> &output)
{
  char *rem_str = NULL;
  char *ori_str = const_cast<char*>(input.c_str());
  char *out_str = strtok_r(ori_str, delim, &rem_str);

  while (out_str)
  {
    output.push_back(std::string(out_str));
    out_str = strtok_r(NULL, delim, &rem_str);
  }
}

bool getCameraTypeAndBusno(const std::string &camera_name, int &camera_type, int &bus_num, std::string lsusb_output="")
{
  std::string chec_usb_devices = "lsusb";
  std::string result = (!lsusb_output.empty()) ? lsusb_output : GetStdoutFromCommand(chec_usb_devices);
  debug << "Checking " << camera_name << " type: \n" << result << std::endl;
  int orbbec_camera_bus_no = -1;
  unsigned char mb_type_flag = 0;
  std::string orbbec_camera_dev;
  std::vector<std::string> camera_dev_vec;
  std::vector<std::string> usb_devices_info;
  // boost::split( usb_devices_info, result, boost::is_any_of( "\n" ), boost::token_compress_on );
  string_split("\n", result, usb_devices_info);
  for( std::vector<std::string>::iterator it = usb_devices_info.begin(); it != usb_devices_info.end(); ++ it )
  {
    if(it->npos != it->find(ORBBEC_CAMERA_VENDOR) || (it->npos != it->find(ORBBEC_CAMERA_VENDOR_DC1)))
    {
      camera_dev_vec.push_back(*it);
      for( std::vector<std::string>::iterator ir = usb_devices_info.begin(); ir != usb_devices_info.end(); ++ ir )
      {
        unsigned char mb_type_temp = 0;

        if (ir->npos != ir->find(HEAD_HUB_VENDOR_PRODUCTOR)
        ||  ir->npos != ir->find(NEW_HEAD_HUB_VENDOR_PRODUCTOR) ) {
          mb_type_temp |= (1 << 0);
          mb_type_flag |= (1 << 0);
          debug << "found HEAD HUB" << std::endl;
        } else if (ir->npos != ir->find(GROUND_HUB_VENDOR_PRODUCTOR)) {
          mb_type_temp |= (1 << 1);
          mb_type_flag |= (1 << 1);
          debug << "found GROUND HUB" << std::endl;
        }

        if(((mb_type_temp & 0x01) && camera_name == HEAD_CAMERA) 
        || ((mb_type_temp & 0x02) && camera_name == GROUND_CAMERA) )
        {
          std::string hub_bus_number = ir->substr(6,1);
          std::string cam_bus_number = it->substr(6,1);

          if( hub_bus_number == cam_bus_number )
          {
            orbbec_camera_bus_no = atoi(cam_bus_number.c_str());
            break;
          }
        }
      }

      if( -1 != orbbec_camera_bus_no ) {
        break;
      }
    }
  }

  if(-1 == orbbec_camera_bus_no)
  {
    debug << "mb_type_flag: " << (mb_type_flag & 0x03) << ", camera_dev_vec.size: " << camera_dev_vec.size() << std::endl;

    auto mb_compatibility_proc = [&] (std::vector<const char*> vec) {
      for( std::vector<std::string>::iterator ir = camera_dev_vec.begin(); ir != camera_dev_vec.end(); ++ir )
      {
        for( std::vector<std::string>::iterator it = usb_devices_info.begin(); it != usb_devices_info.end(); ++it )
        {
          for (auto item : vec)
          {
            if(it->npos != it->find(item)
            && it->substr(6,1) == ir->substr(6,1) )
            {
              camera_dev_vec.erase(ir);
              if (1 >= camera_dev_vec.size()) goto end_label;
            }
          }
        }
      }

      end_label:
      if (1 == camera_dev_vec.size()) {
        orbbec_camera_dev = camera_dev_vec[0];
        if (orbbec_camera_dev.npos != orbbec_camera_dev.find(ORBBEC_CAMERA_VENDOR) || (orbbec_camera_dev.npos != orbbec_camera_dev.find(ORBBEC_CAMERA_VENDOR_DC1))) {
          orbbec_camera_bus_no = atoi(orbbec_camera_dev.substr(6,1).c_str());
        }
      }
    };

    if (1 == (mb_type_flag & 0x03) && camera_name == GROUND_CAMERA) 
    { // only has head hub
      debug << "old MB only has head hub for GROUND_CAMERA." << std::endl;
      mb_compatibility_proc( std::vector<const char*>{HEAD_HUB_VENDOR_PRODUCTOR, NEW_HEAD_HUB_VENDOR_PRODUCTOR} );
    }
    else if (2 == (mb_type_flag & 0x03) && camera_name == HEAD_CAMERA) 
    { // only has ground hub
      debug << "new MB only has ground hub for HEAD_CAMERA." << std::endl;
      mb_compatibility_proc( std::vector<const char*>{GROUND_HUB_VENDOR_PRODUCTOR} );
    }
  }

  if (-1 != orbbec_camera_bus_no) {
    bus_num = orbbec_camera_bus_no;
    debug << "Using ORBBEC camera: " << orbbec_camera_dev << ", " << orbbec_camera_bus_no << std::endl;
    camera_type = ORBBEC_CAMERA_TYPE;
  } else {
    debug << "Using INMOTION camera." << std::endl;
    camera_type = INMOTION_CAMERA_TYPE;
  }

  return true;
}

void get_camera_info_list()
{
  int camera_type, camera_bus_num;

  std::vector<std::string> camera_enum;
  camera_enum.push_back(HEAD_CAMERA);
  camera_enum.push_back(GROUND_CAMERA);

  std::ostringstream oss;

  std::string lsusb_output = "";
#ifdef _ENUM_TEST_
  std::map<std::string, std::string> test_map;
  test_map.insert({"OLD_MB_ONLY_HEAD_HUB__ALL_INMOTION", OLD_MB_ONLY_HEAD_HUB__ALL_INMOTION});
  test_map.insert({"OLD_MB_ONLY_HEAD_HUB__HEAD_INMOTION_GROUND_ORBBEC", OLD_MB_ONLY_HEAD_HUB__HEAD_INMOTION_GROUND_ORBBEC});
  test_map.insert({"OLD_MB_ONLY_HEAD_HUB__HEAD_ORBBEC_GROUND_INMOTION", OLD_MB_ONLY_HEAD_HUB__HEAD_ORBBEC_GROUND_INMOTION});
  test_map.insert({"NEW_MB_ONLY_GROUND_HUB__ALL_ORBBEC", NEW_MB_ONLY_GROUND_HUB__ALL_ORBBEC});
  test_map.insert({"NEW_MB_ONLY_GROUND_HUB__HEAD_INMOTION_GROUND_ORBBEC", NEW_MB_ONLY_GROUND_HUB__HEAD_INMOTION_GROUND_ORBBEC});
  test_map.insert({"NEW_MB_ONLY_GROUND_HUB__HEAD_ORBBEC_GROUND_INMOTION", NEW_MB_ONLY_GROUND_HUB__HEAD_ORBBEC_GROUND_INMOTION});
  test_map.insert({"MB_BOTH_HEAD_GROUND_HUB__ALL_INMOTION", MB_BOTH_HEAD_GROUND_HUB__ALL_INMOTION});
  test_map.insert({"MB_BOTH_HEAD_GROUND_HUB__ALL_ORBBEC", MB_BOTH_HEAD_GROUND_HUB__ALL_ORBBEC});
  test_map.insert({"MB_BOTH_HEAD_GROUND_HUB__HEAD_INMOTION_GROUND_ORBBEC", MB_BOTH_HEAD_GROUND_HUB__HEAD_INMOTION_GROUND_ORBBEC});
  test_map.insert({"MB_BOTH_HEAD_GROUND_HUB__HEAD_ORBBEC_GROUND_INMOTION", MB_BOTH_HEAD_GROUND_HUB__HEAD_ORBBEC_GROUND_INMOTION});
  for (auto item : test_map) {
    std::cout << "\n" << item.first << std::endl;
    lsusb_output = item.second;
#endif

  for (int i=0; i< camera_enum.size(); i++)
  {
    bool res = getCameraTypeAndBusno(camera_enum[i], camera_type, camera_bus_num, lsusb_output);
    if (camera_type == INMOTION_CAMERA_TYPE) {
      oss << camera_enum[i] << "," << INMOTION_CAMERA_FLAG << "," << INMOTION_CAMERA_TYPE << ", " << std::endl;
    } else if (camera_type == ORBBEC_CAMERA_TYPE) {
      oss << camera_enum[i] << "," << ORBBEC_CAMERA_FALG   << "," << ORBBEC_CAMERA_TYPE << ","  << camera_bus_num << std::endl;
    }

    std::cout << oss.str();
    oss.str("");
  }

#ifdef _ENUM_TEST_
  }
#endif
}

int getCameraTypeAndBusnoFromFile(const std::string &camera_name, int *bus_num)
{
  std::string name_file_path = "/tmp/test_camera_type.txt";

  std::ifstream config_file;
  std::map<std::string, std::vector<std::string> > camera_map;

  config_file.open(name_file_path, std::ifstream::in);
  if (config_file.is_open())
  {
    std::string line;
    while (getline(config_file, line)) {
      std::vector<std::string> v;
      string_split(",", line, v);
      camera_map.insert({v[0], v});
    }

    config_file.close();
  }
  
  for (auto item : camera_map) {
    debug << item.second[0] <<", "<< item.second[1] <<", "<< item.second[2] << ", " << item.second[3] << std::endl;

    if (item.first == camera_name)
    {
      if (bus_num && item.second[1] == ORBBEC_CAMERA_FALG)
      {
        *bus_num = atoi(item.second[3].c_str());
      }

      return atoi(item.second[2].c_str());
    }
  }

  return -1;
}


int main(int argc, char** argv) {
#ifdef _READ_TEST_
  int camera_type, camera_bus_num;
  camera_type = getCameraTypeAndBusnoFromFile(HEAD_CAMERA, &camera_bus_num);
  debug << "camera_type: " << camera_type << ", camera_bus_num: " << camera_bus_num << std::endl;

  camera_type = getCameraTypeAndBusnoFromFile(GROUND_CAMERA, &camera_bus_num);
  debug << "camera_type: " << camera_type << ", camera_bus_num: " << camera_bus_num << std::endl;
#else
  get_camera_info_list();
#endif

  return 0;
}

/*
 * compile: 
 * g++ -std=c++11               camera_type_detector.cpp -o detect_camera_type
 * g++ -std=c++11 -D_DEBUG_     camera_type_detector.cpp -o camera_type_detector_debug
 * g++ -std=c++11 -D_ENUM_TEST_ camera_type_detector.cpp -o camera_type_detector_test
 */
