#!/usr/bin/env python
import sys
import subprocess
import json
from set_etc_hosts_mode import set_etc_hosts_mode
from set_etc_hosts_mode import AUTO_WORD, REMOTE_WORD

ON_WORD = "ON"
OFF_WORD = "OFF"

class RealRobotCli(object):

    def __init__(self, debug=False):

        # global variables
        self.text_log = ""
        self._debug = debug
        self.robot_url = None

    def append_text_log(self, text):
        self.text_log = self.text_log + " == " + text
        if self._debug:
            print(text)
    def get_text_log(self):
        return self.text_log

    def get_robot_url(self):
        return self.robot_url

    def get_device_husarnet_link(self):

        command = 'sudo husarnet websetup'

        p = subprocess.Popen(command, shell=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        (output, err) = p.communicate()
        p_status = p.wait()

        # Go to https://app.husarnet.com/husarnet/fc94XXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXX
        #  to manage your network from web browser.\n
        first_word_id = err.split(" ")[0]

        if first_word_id == "Go":
            # No Error message: sudo: unable to resolve host rdaneel-laptop
            device_husarnet_link = err.split(" ")[2]
        elif first_word_id == "sudo:":
            # No Error message: sudo: unable to resolve host rdaneel-laptop
            device_husarnet_link = err.split(" ")[7]
        else:
            # Something else went wrong:
            self.append_text_log("Unexpected Error message in GetLink:"+str(err))
            device_husarnet_link = None

        return device_husarnet_link

    def turn_on_off_setup(self, turn_on_off_action, device_name):
        """
        It cleans up the system so that it has the correct setup to
        work with ROS through real robot connection (ON_WORD) or without (OFF_WORD).
        :return:
        """
        robot_url_status = True

        # We check that the word is correct:
        if turn_on_off_action == ON_WORD or turn_on_off_action == OFF_WORD:
            if turn_on_off_action == ON_WORD:
                mode = REMOTE_WORD
                # Because we want to TUNR ON, we will need to get the URL
                # We get the URL for the real robot connection
                self.robot_url = real_robot_cli.get_device_husarnet_link()
                robot_url_status = (self.robot_url is not None)
            else:
                self.robot_url = None
                mode = AUTO_WORD

            mode_success, msg_out = set_etc_hosts_mode(mode=mode, device_name=device_name)

        else:
            msg_out = "Wrong activation word, only ON or OFF are supported."
            mode_success = False

        self.append_text_log(msg_out)
        success = robot_url_status and mode_success
        return success


if __name__ == "__main__":
    if len(sys.argv) > 2:

        real_robot_cli = RealRobotCli()

        device_to_add_name = sys.argv[1]
        # ON or OFF
        turn_on_off_action = sys.argv[2]

        # We turn ON or OFF the connection setup
        turn_on_off_status = real_robot_cli.turn_on_off_setup(  turn_on_off_action=turn_on_off_action,
                                                                device_name=device_to_add_name)

        print("robot_url=>" + str(real_robot_cli.get_robot_url()))
        print(json.dumps({
            'success': turn_on_off_status,
            'msg': real_robot_cli.get_text_log()
        }))
    else:
        print(json.dumps({
            'success': False,
            'msg': "Use: python real_robot_cli.py device_to_add_name ON/OFF"
        }))
