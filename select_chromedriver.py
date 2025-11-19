# selenium requires an additional programm to automate your chrome browser
# this function select hopefully the right version for you since the
# build-in function within selenium didnt work

import platform
import struct

def select_chromedriver() -> str:
    os_name = platform.system().lower()
    machine_type = platform.machine().lower()

    # Windows
    if os_name == "windows":
        if struct.calcsize("P") * 8 == 64:  # 64-bit
            return r"chromedrivers/win64/chromedriver.exe"
        else:  # 32-bit
            return r"chromedrivers/win32/chromedriver.exe"

    # macOS
    elif os_name == "darwin":
        if machine_type == "arm64" or machine_type == "aarch64":  # Apple Silicon (M1/M2)
            return r"chromedrivers/mac-arm64/chromedriver"
        else:  # Intel Mac
            return r"chromedrivers/mac-x64/chromedriver"

    # Linux
    elif os_name == "linux":
        if machine_type == "x86_64" or machine_type == "amd64":  # 64-bit
            return r"chromedrivers/linux64/chromedriver"
        else:  # 32-bit
            return r"none"

    # unknown os
    else:
        return "none"