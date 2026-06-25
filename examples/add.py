from windowsctxmenu import add_shell

add_shell(
    "OpenFolderWithCode",
    r'"C:\Program Files\Microsoft VS Code\Code.exe" "%V"',
    scope="background",
    label="Open Folder with Code",
    icon=r"C:\Program Files\Microsoft VS Code\Code.exe",
)
add_shell(
    "OpenWithCode",
    r'"C:\Program Files\Microsoft VS Code\Code.exe" "%1"',
    scope="file",
    label="Open with Code",
    icon=r"C:\Program Files\Microsoft VS Code\Code.exe",
)
add_shell(
    "OpenPwshHere",
    r'powershell.exe -NoExit -Command "Set-Location -LiteralPath \"%V\""',
    scope="background",
    label="Open PowerShell here",
    icon="powershell.exe",
)
