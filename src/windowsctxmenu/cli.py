"""The ``switchmenu`` command: toggle the Windows 11 classic context menu."""

import subprocess
import time
import winreg

_KEY = r"Software\Classes\CLSID\{86ca1aa0-34aa-4e8b-a509-50c905bae2a2}\InprocServer32"
_PARENT = _KEY.rsplit("\\", 1)[0]

_ACCESS = winreg.KEY_WOW64_64KEY


def _is_classic_active() -> bool:
    try:
        with winreg.OpenKeyEx(winreg.HKEY_CURRENT_USER, _KEY, 0,
                              winreg.KEY_READ | _ACCESS) as k:
            value, kind = winreg.QueryValueEx(k, "")  # "" == the (Default) value
            return kind == winreg.REG_SZ and value == ""
    except FileNotFoundError:
        return False


def _restart_explorer() -> None:
    subprocess.run(["taskkill", "/f", "/im", "explorer.exe"],
                   check=False, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    time.sleep(1)
    subprocess.Popen(["explorer.exe"])


def main() -> None:
    if _is_classic_active():
        winreg.DeleteKeyEx(winreg.HKEY_CURRENT_USER, _KEY, _ACCESS, 0)
        try:
            winreg.DeleteKeyEx(winreg.HKEY_CURRENT_USER, _PARENT, _ACCESS, 0)
        except OSError:
            # Parent has other subkeys or is already gone; that's fine.
            pass
        print("Switched to: new menu")
    else:
        with winreg.CreateKeyEx(winreg.HKEY_CURRENT_USER, _KEY, 0,
                                winreg.KEY_WRITE | _ACCESS) as k:
            winreg.SetValueEx(k, "", 0, winreg.REG_SZ, "")
        print("Switched to: classic menu")

    _restart_explorer()


if __name__ == "__main__":
    main()