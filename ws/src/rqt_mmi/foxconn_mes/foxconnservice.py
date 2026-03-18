#!/usr/bin/env python

#encoding=utf-8
import json
import requests
from requests.exceptions import ConnectionError,Timeout,RequestException,HTTPError
import sys
reload(sys)
sys.setdefaultencoding('utf-8')
FOXCONN_MES_CHECK_URL = "http://ftctwmes.efoxconn.com:8412/mom/api/mes/temi/queryNextAndCurrStation"
FOXCONN_MES_URL_UPLOAD_URL =  "http://ftctwmes.efoxconn.com:8412/mom/api/mes/temi/receiveCheckData"
headers = {}
files=[

]
current_station = ""
msg = ""
def doGetUnitInfo(_str_sn,station_name):
    status = False
    serialNumber = str(_str_sn)
    msg = "check network"
    checkData = {
        "serial_number":serialNumber
    }
    try:
        response = requests.request("POST",FOXCONN_MES_CHECK_URL,headers=headers,data=checkData,files=files,timeout=15)
        response.raise_for_status()
        response_data = json.loads(response.text.encode("utf-8"))
        success = response_data.get("success")
        print("doGetUnitInfo response_data:{}".format(response_data))
    except ConnectionError as e:
        print("ConnectionError:{}".format(e))
        return  
    except Timeout as e:
        print("Timeout:{}".format(e))
        return
    except RequestException as e:
        print("RequestException:{}".format(e))
        return
    except HTTPError as e:
        print("HTTPError:{}".format(e))
        return
    
    if success:
        current_station = response_data.get("data",{}).get("currStation")
        print("station name:{}  current station:{}".format(station_name,current_station))
        if(current_station == station_name):
            return 0
        else:
            print("current station is:{}".format(current_station))
            return
    else:
        msg = response_data.get("msg")
        print("error msg:{}".format(msg))
        return 


def doReport(sSN,bpass,data,station_name):
    serialNumber = str(sSN)
    
    upload_data = {
        "serial_number": serialNumber,
        "station_no": station_name,
        "tester": "temi",
        "test_result":None,
        "test_data":None,
        "test_source": "temi",
    }
    
    try:     
        if bpass:
            upload_data["test_result"] = "OK"
            upload_data["test_data"] = json.dumps(data)
            #json_upload_data = json.dumps(upload_data)
        else:
            upload_data["test_result"] = "NG"
            upload_data["test_data"] = json.dumps(data)
            #json_upload_data = json.dumps(upload_data)
            
        response = requests.request("POST",FOXCONN_MES_URL_UPLOAD_URL,headers=headers,data=upload_data,timeout=15)
        response.raise_for_status()
        response_data = json.loads(response.text.encode("utf-8"))
        success = response_data.get("success")
        status = response_data.get("status")        
        msg = response_data.get("msg")
        print("success:{} status:{} msg:{}".format(success,status,msg))
        # respose_data = response.get("data")
    except ConnectionError as e:
        print("ConnectionError:{}".format(e))
        return
    except Timeout as e:
        print("Timeout:{}".format(e))
        return
    except RequestException as e:
        print("RequestException:{}".format(e))
        return
    except HTTPError as e:
        print("HTTPError:{}".format(e))
        return 
    
    if success:
        return 0
    else:
        print("upload fail:{}".format(msg))
        return 

