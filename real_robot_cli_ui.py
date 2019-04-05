#!/usr/bin/env python3
import npyscreen
import time
import getpass
from real_robot_cli import RealRobotCli


class App(npyscreen.StandardApp):
    def onStart(self):
        self.addForm("MAIN", MainForm, name="ROSDS Real Robot CLIENT")


class MainForm(npyscreen.ActionFormMinimal):
    # Constructor
    def create(self):
        # Add the TitleText widget to the form
        instructions1 = "Type your desired Device name."
        instructions2 = "Select to turn ON or OFF the real robot Connection."
        instructions3 = "Select Ok to EXIT"
        self.instructions1 = self.add(npyscreen.TitleFixedText,
                                      name="Step 1:",
                                      editable=False,
                                      value=instructions1,
                                      color="CAUTION")
        self.instructions2 = self.add(npyscreen.TitleFixedText,
                                      name="Step 2:",
                                      editable=False,
                                      value=instructions2,
                                     color="CAUTION")
        self.instructions3 = self.add(npyscreen.TitleFixedText,
                                      name="How To EXIT:",
                                      editable=False,
                                      value=instructions3,
                                     color="GOOD")

        self.status = self.add(npyscreen.TitleFixedText, name="STATUS:", editable=False, value="OFF")
        self.device_url = self.add(npyscreen.TitleFixedText, name="Robot URL:", editable=False, value="None")
        self.device_name = self.add(npyscreen.TitleText, name="Device Name :", value="my_device")
        self.on_off = self.add(npyscreen.TitleSelectOne, max_height=2, value=[1, ], name="Pick One",
                   values=["ON", "OFF"], scroll_exit=True)
        # Events
        self.on_off.when_value_edited = self._method_mode_change

        # Classes for functionality
        self.real_robot_cli = RealRobotCli()

    # Override method that triggers when you click the "ok"
    def on_ok(self):
        # Before exiting we need to turn off the system if it was ON
        mode_int = self.on_off.value[0]
        mode = self.convert_int_to_mode(mode_int)

        if mode == "ON":
            self.spawn_notify_popup(mode="OFF")

        self.parentApp.setNextForm(None)
    # Override method that triggers when you click the "cancel"
    def convert_int_to_mode(self, mode_int):    
        if mode_int == 1:
            mode = "OFF"
        else:
            mode = "ON"

        return mode



    def _method_mode_change(self):
        """
        We execute the functions to update the status
        :return:
        """
        mode_int = self.on_off.value[0]
        mode = self.convert_int_to_mode(mode_int)
        self.spawn_notify_popup(mode)

    def spawn_notify_popup(self, mode):
        message_to_display = 'Turning {} the RealRobotConnection...Please Wait...'.format(mode)
        npyscreen.notify(message_to_display, title='WORKING...')

        # We do all the work
        turn_on_off_status = self.real_robot_cli.turn_on_off_setup(turn_on_off_action=mode,
                                                                    device_name=self.device_name.value)

        if turn_on_off_status:
            # Update Mode Status
            self.status.value = mode
            self.status.display()

            # Update URL Device
            self.device_url.value = str(self.real_robot_cli.get_robot_url())
            self.device_url.display()


        time.sleep(1.0)

def main_method():

    # We check that the user is executing with root privilages
    # So that the /etc/hosts can be executed

    username = getpass.getuser()
    print("username="+str(username))
    if username != "root":
        print("You aren't root, please execute this python script as root")
        print("The reason is that the /etc/hosts will be edited and sudo privilages are needed")
    else:
        print("Hello, " + str(username))
        MyApp = App()
        MyApp.run()

if __name__ == "__main__":
    main_method()
