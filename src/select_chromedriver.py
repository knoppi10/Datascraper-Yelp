# selenium requires an additional program to automate your Chrome browser.
# This function selects the right ChromeDriver binary depending on the
# operating system and CPU architecture.
#
# The chromedrivers can be found in the `chromedrivers/` folder and were
# downloaded from the official Chrome for Testing page.
# https://googlechromelabs.github.io/chrome-for-testing/#stable

import platform
import struct

def select_chromedriver() -> str:
    """
    Return the path to the correct ChromeDriver for this system.

    The function assumes the following folder structure relative to this file:

        chromedrivers/
            win32/chromedriver.exe
            win64/chromedriver.exe
            mac-x64/chromedriver
            mac-arm64/chromedriver
            linux64/chromedriver

    Returns
    -------
    str
        Absolute path to the ChromeDriver binary. If the OS/architecture
        cannot be detected, returns the string "none".
    """
    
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