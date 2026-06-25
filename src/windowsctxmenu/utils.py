import fnmatch
import winreg

ACCESS = winreg.KEY_WOW64_64KEY

HIVES = {
    "HKCU": winreg.HKEY_CURRENT_USER,
    "HKLM": winreg.HKEY_LOCAL_MACHINE,
}

CLASSES = "Software\\Classes\\"

TYPE_SUFFIX = {
    "shell": "shell",
    "handler": r"shellex\ContextMenuHandlers",
}

BLOCKED_PATH = r"Software\Microsoft\Windows\CurrentVersion\Shell Extensions\Blocked"

SCOPE_BASES = {
    "file": ["*"],
    "directory": ["Directory"],
    "background": [r"Directory\Background"],
    "folder": ["Folder"],
    "drive": ["Drive"],
    "allfiles": ["AllFilesystemObjects"],
    "image": [r"SystemFileAssociations\image"],
    "video": [r"SystemFileAssociations\video"],
    "audio": [r"SystemFileAssociations\audio"],
}
SCOPE_BASES["all"] = [
    b
    for k in ("file", "directory", "background", "folder", "drive", "allfiles")
    for b in SCOPE_BASES[k]
]

SPECIAL_CLSIDS = {
    "photos": "{BFE0E2A4-C70C-4AD7-AC3D-10D1ECEBB5B4}",
    "edit with photos": "{BFE0E2A4-C70C-4AD7-AC3D-10D1ECEBB5B4}",
    "share": "{E2BF9676-5F8F-435C-97EB-11607A5BEDF7}",
    "give access to": "{f81e9010-6ea4-11ce-a7ff-00aa003ca9f6}",
    "cast to device": "{7AD84985-87B4-4a16-BE58-8B72A5B390F7}",
    "include in library": "{3dad6c5d-2167-4cae-9914-f99e41c12cfa}",
    "restore previous versions": "{596AB062-B4D2-4215-9F74-E9109B0A8153}",
    "scan with microsoft defender": "{09A47860-11B0-4DA5-AFA5-26D86198A780}",
    "edit in notepad": "{CA6CC9F1-867A-481E-951E-A28C5E4F01EA}",
}


def is_guid(text):
    text = text.strip()
    return text.startswith("{") and text.endswith("}") and len(text) == 38


def resolve_clsid(name_or_clsid):
    if is_guid(name_or_clsid):
        return name_or_clsid
    return SPECIAL_CLSIDS.get(name_or_clsid.strip().lower())


def read_value(handle, value_name):
    try:
        value, _ = winreg.QueryValueEx(handle, value_name)
    except OSError:
        return None
    return value if isinstance(value, str) else None


def set_value(root, path, value_name, value):
    with winreg.CreateKeyEx(root, path, 0, winreg.KEY_WRITE | ACCESS) as handle:
        winreg.SetValueEx(handle, value_name, 0, winreg.REG_SZ, value)


def match_subkeys(root, base_path, pattern):
    try:
        handle = winreg.OpenKey(root, base_path, 0, winreg.KEY_READ | ACCESS)
    except FileNotFoundError:
        return []
    pat = pattern.lower()
    names = []
    try:
        i = 0
        while True:
            try:
                child = winreg.EnumKey(handle, i)
            except OSError:
                break
            i += 1
            if fnmatch.fnmatch(child.lower(), pat):
                names.append(child)
    finally:
        winreg.CloseKey(handle)
    return names


def scope_bases(root, scope):
    if scope.startswith("sfa:"):
        return [
            "SystemFileAssociations\\" + n
            for n in match_subkeys(root, CLASSES + "SystemFileAssociations", scope[4:])
        ]
    if scope.startswith("."):
        return ["SystemFileAssociations\\" + scope]
    if "*" in scope or "?" in scope:
        return match_subkeys(root, CLASSES.rstrip("\\"), scope)
    try:
        return SCOPE_BASES[scope]
    except KeyError:
        valid = ", ".join(sorted(SCOPE_BASES))
        raise ValueError(
            f"Invalid scope: {scope!r}. Valid: {valid}, '.ext', 'VLC.*', 'sfa:<glob>'."
        )


def delete_key_recursive(root, subkey):
    try:
        handle = winreg.OpenKey(
            root, subkey, 0, winreg.KEY_READ | winreg.KEY_WRITE | ACCESS
        )
    except FileNotFoundError:
        return False
    try:
        while True:
            try:
                child = winreg.EnumKey(handle, 0)
            except OSError:
                break
            delete_key_recursive(handle, child)
    finally:
        winreg.CloseKey(handle)
    winreg.DeleteKeyEx(root, subkey, ACCESS, 0)
    return True
