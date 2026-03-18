#!/usr/bin/env python

#encoding: utf-8
from imp import reload
import sys
import socket
import json
import requests
import re

reload(sys)
sys.setdefaultencoding('utf-8')

TOPWISE_MES_URL = "http://192.168.19.88:85/Service.asmx?wsdl"
headers = {
    'Content-Type': 'application/soap+xml; charset=utf-8'
}

def doGetUnitInfo(_str_sn,station_name):

    if not checkInternetSocket():
        return 
    serialNumber = str(_str_sn)
    try:
        payload_check_route_info = """<?xml version=\"1.0\" encoding=\"utf-8\"?>
            <soap12:Envelope xmlns:xsi=\"http://www.w3.org/2001/XMLSchema-instance\" xmlns:xsd=\"http://www.w3.org/2001/XMLSchema\" xmlns:soap12=\"http://www.w3.org/2003/05/soap-envelope\">
                <soap12:Body>
                    <CheckRoute xmlns=\"http://tempuri.org/\">
                        <gx>{}</gx>
                        <barcode>{}</barcode>
                    </CheckRoute>
                </soap12:Body>
            </soap12:Envelope>""".format(station_name, serialNumber)
        response = requests.request("POST", TOPWISE_MES_URL, headers=headers, data=payload_check_route_info)
        print("DoGetInfo======:{}".format(response.text))
        topwise_check_route_result = re.findall("<CheckRouteResult>(.*?)</CheckRouteResult>", response.text)
        feedback_result = topwise_check_route_result[0].split(',')[0]
        feedback_msg = topwise_check_route_result[0].split(',')[1]
        print("{} = {}".format(feedback_result,feedback_msg))
    except:
        print("something wrong happen of doGetUnitInfo")
        return 
    if feedback_result == "OK":
        return 0
    else:
        print("check route fail:{}".format(feedback_msg))
        return 

def doReport(sSN,bpass,data,station_name):
    serialNumber = str(sSN)
    operator = "temi"
    try:
        payload_upload_route_info = """<?xml version="1.0" encoding="utf-8"?>
        <soap12:Envelope xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" xmlns:xsd="http://www.w3.org/2001/XMLSchema" xmlns:soap12="http://www.w3.org/2003/05/soap-envelope">
        <soap12:Body>
            <TestResultUpload xmlns="http://tempuri.org/">
            <gx>{}</gx>
            <barcode>{}</barcode>
            <csjg>{}</csjg>
            <csry>{}</csry>
            </TestResultUpload>
        </soap12:Body>
        </soap12:Envelope>""".format("M", "00123060004", "PASS,BURN-IN", "Temi")        
        if bpass:
            test_result_format = "PASS" + "," + json.dumps(data) 
            payload_upload_route_info = """<?xml version="1.0" encoding="utf-8"?>
                <soap12:Envelope xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" xmlns:xsd="http://www.w3.org/2001/XMLSchema" xmlns:soap12="http://www.w3.org/2003/05/soap-envelope">
                <soap12:Body>
                    <TestResultUpload xmlns="http://tempuri.org/">
                    <gx>{}</gx>
                    <barcode>{}</barcode>
                    <csjg>{}</csjg>
                    <csry>{}</csry>
                    </TestResultUpload>
                </soap12:Body>
                </soap12:Envelope>""".format(station_name, serialNumber, test_result_format, "Temi")
             
        else:
            test_result_format = "FAIL" + "," + json.dumps(data) 
            payload_upload_route_info = """<?xml version="1.0" encoding="utf-8"?>
                <soap12:Envelope xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" xmlns:xsd="http://www.w3.org/2001/XMLSchema" xmlns:soap12="http://www.w3.org/2003/05/soap-envelope">
                <soap12:Body>
                    <TestResultUpload xmlns="http://tempuri.org/">
                    <gx>{}</gx>
                    <barcode>{}</barcode>
                    <csjg>{}</csjg>
                    <csry>{}</csry>
                    </TestResultUpload>
                </soap12:Body>
                </soap12:Envelope>""".format(station_name, serialNumber, test_result_format, "Temi")
            
        print("station_name:{},SN:{},test result:{},operator{}".format(station_name,serialNumber,test_result_format,operator))
        response = requests.request("POST", TOPWISE_MES_URL, headers=headers, data=payload_upload_route_info)
        print("UploadInfo======:{}".format(response.text))
        test_upload_route_result = re.findall("<TestResultUploadResult>(.*?)</TestResultUploadResult>", response.text)
        feedback_result = test_upload_route_result[0].split(',')[0]
        feedback_msg = test_upload_route_result[0].split(',')[1]
    except:
        print("something wrong was happen of doReport")
        return 

    if feedback_result == "OK":
        return 0
    else:
        print("upload fail:{}".format(feedback_msg))
        return 

# check network connection here
def checkInternetSocket(host="192.168.19.88", port=85, timeout=4):
    try:
        socket.setdefaulttimeout(timeout)
        socket.socket(socket.AF_INET, socket.SOCK_STREAM).connect((host, port))
        print("network connection check success !!")
        return True
    except socket.error as ex:
        print(ex)
        return False