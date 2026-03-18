# Linux/Windows console color control
import ctypes

####################
#	Linux Color
####################


# Text color escape sequence
class bcolors:
    PURPLE = '\033[95m'
    BLUE = '\033[94m'
    GREEN = '\033[92m'
    YELLOW = '\033[93m'
    RED = '\033[91m'
    ENDC = '\033[0m'
    BOLD = '\033[1m'
    UNDERLINE = '\033[4m'

#####################
#	Windows Color
#####################

STD_INPUT_HANDLE = -10
STD_OUTPUT_HANDLE = -11
STD_ERROR_HANDLE = -12
FOREGROUND_BLACK = 0x0
FOREGROUND_BLUE = 0x01  # text color contains blue.
FOREGROUND_GREEN = 0x02  # text color contains green.
FOREGROUND_RED = 0x04  # text color contains red.
FOREGROUND_INTENSITY = 0x08  # text color is intensified.
BACKGROUND_BLUE = 0x10  # background color contains blue.
BACKGROUND_GREEN = 0x20  # background color contains green.
BACKGROUND_RED = 0x40  # background color contains red.
BACKGROUND_INTENSITY = 0x80  # background color is intensified.


class WinColor:
    ''' See http://msdn.microsoft.com/library/default.asp?url=/library/en-us/winprog/winprog/windows_api_reference.asp
	for information on Windows APIs. - www.jb51.net'''

    def __init__(self):
        self.std_out_handle = ctypes.windll.kernel32.GetStdHandle(
            STD_OUTPUT_HANDLE)

    def set_cmd_color(self, color, handle=None):
        """(color) -> bit
		Example: set_cmd_color(FOREGROUND_RED | FOREGROUND_GREEN | FOREGROUND_BLUE | FOREGROUND_INTENSITY)
		"""
        if handle is None:
            handle = self.std_out_handle
        bool = ctypes.windll.kernel32.SetConsoleTextAttribute(handle, color)
        return bool

    def print_red_text(self, print_text):
        self.set_cmd_color(FOREGROUND_RED | FOREGROUND_INTENSITY)
        print print_text
        self.reset_color()

    def print_green_text(self, print_text):
        self.set_cmd_color(FOREGROUND_GREEN | FOREGROUND_INTENSITY)
        print print_text
        self.reset_color()

    def print_blue_text(self, print_text):
        self.set_cmd_color(FOREGROUND_BLUE | FOREGROUND_INTENSITY)
        print print_text
        self.reset_color()

    def print_red_text_with_blue_bg(self, print_text):
        self.set_cmd_color(FOREGROUND_RED | FOREGROUND_INTENSITY |
                           BACKGROUND_BLUE | BACKGROUND_INTENSITY)
        print print_text
        self.reset_color()

    def set_green_text(self):
        self.set_cmd_color(FOREGROUND_GREEN | FOREGROUND_INTENSITY)

    def set_red_text(self):
        self.set_cmd_color(FOREGROUND_RED | FOREGROUND_INTENSITY)

    def set_yellow_text(self):
        self.set_cmd_color(FOREGROUND_INTENSITY | FOREGROUND_RED |
                           FOREGROUND_GREEN)

    def reset_color(self):
        self.set_cmd_color(FOREGROUND_RED | FOREGROUND_GREEN | FOREGROUND_BLUE)
