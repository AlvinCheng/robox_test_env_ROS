#!/usr/bin/env python
from base.section_base import SectionBase
from utils import helpers
from utils import config
import subprocess
class ATPSpeakers(SectionBase):

    def __init__(self):
        super(ATPSpeakers, self).__init__(config.ATP_SPEAKERS_TEST)

    def are_all_tests_ok(self):
        if self.upper_ok and self.lower_ok and self.noise_ok:
            return True
        else:
            return False

    def resetParams(self):
        self.output = ""
        self.upper_ok = False
        self.lower_ok = False
        self.noise_ok = False
        self.section_status = config.SECTION_TESTING

    def start_calibration(self):
        # over write
        self.start_test()

    def start_test(self):
        # over write
        # what do we check here
        self.resetParams()
        self.log_to_screen("Speaker is testing")
        self.log_to_screen("Audio test File copying to tablet device..")

        android_serial = helpers.get_android_serial()
        self.log_to_screen("android_serial:{}".format(android_serial))
        #com.roboteam.teamy.engineering/com.roboteam.teamy.engineering.test.tablet.video.VideoActivity
        #com.roboteam.teamy.engineering/com.roboteam.teamy.engineering.detection.video.VideoActivity
        command = "adb -s {} shell am start -n com.roboteam.teamy.engineering/com.roboteam.teamy.engineering.test.tablet.video.VideoActivity".format(
            android_serial)
        # play the audio
        popen = subprocess.Popen(command, stdout=subprocess.PIPE, shell=True)
        self.output = popen.communicate()[0]
        self.log_to_screen(self.output)

        self.roboxHelper.set_tilt_equalizer("soft_unmute")
        self.roboxHelper.set_tilt_equalizer("soft_mute_ch3")
        question = config.STR_SPEAKER_UPPER_CHECK
        ans = self.pop_dialog_and_wait(question)
        if ans:
            self.log_to_screen(" ---- Success")
            self.upper_ok = True
        else:
            self.upper_ok = False
            self.log_to_screen(" ---- Failed")

        self.roboxHelper.set_tilt_equalizer("soft_unmute")
        self.roboxHelper.set_tilt_equalizer("soft_mute_ch1")
        self.roboxHelper.set_tilt_equalizer("soft_mute_ch2")
        question = config.STR_SPEAKER_LOWER_CHECK
        ans = self.pop_dialog_and_wait(question)
        if ans:
            self.log_to_screen(" ---- Success")
            self.lower_ok = True
        else:
            self.lower_ok = False
            self.log_to_screen(" ---- Failed")

        self.roboxHelper.set_tilt_equalizer("soft_unmute")
        question = config.STR_SPEAKER_NOISE_CHECK
        ans = self.pop_dialog_and_wait(question)
        if ans:
            self.log_to_screen(" ---- Failed")
            self.noise_ok = False
        else:
            self.noise_ok = True
            self.log_to_screen(" ---- Success")

        command="adb -s {} shell am force-stop com.roboteam.teamy.engineering".format(android_serial)
        popen = subprocess.Popen(command, stdout=subprocess.PIPE, shell=True)
        print "command:{}".format(command)

        self.log_to_screen("FINISHED.")

        self.end_test()
