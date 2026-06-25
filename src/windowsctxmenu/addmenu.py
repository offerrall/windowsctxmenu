import winreg

from .utils import (
    ACCESS,
    BLOCKED_PATH,
    CLASSES,
    HIVES,
    read_value,
    resolve_clsid,
    scope_bases,
    set_value,
)


def add_shell(
    name,
    command,
    scope="file",
    label=None,
    icon=None,
    hive="HKCU",
    extended=False,
):
    root = HIVES[hive]
    results = []
    for base in scope_bases(root, scope):
        rel = base + "\\shell\\" + name
        path = CLASSES + rel
        try:
            set_value(root, path, "", label or name)
            if icon:
                set_value(root, path, "Icon", icon)
            if extended:
                set_value(root, path, "Extended", "")
            set_value(root, path + "\\command", "", command)
            results.append(f"added: [{hive}] {rel}")
        except PermissionError:
            results.append(f"no permission (run as admin): [{hive}] {rel}")
    if not results:
        results.append(f"no targets: {name}  (scope={scope})")
    return results


def add_handler(name, clsid, scope="file", hive="HKCU"):
    root = HIVES[hive]
    results = []
    for base in scope_bases(root, scope):
        rel = base + "\\shellex\\ContextMenuHandlers\\" + name
        path = CLASSES + rel
        try:
            set_value(root, path, "", clsid)
            results.append(f"added: [{hive}] {rel}")
        except PermissionError:
            results.append(f"no permission (run as admin): [{hive}] {rel}")
    if not results:
        results.append(f"no targets: {name}  (scope={scope})")
    return results


def unblock(name_or_clsid):
    clsid = resolve_clsid(name_or_clsid)
    if clsid is None:
        return [f"unknown CLSID: {name_or_clsid!r}"]
    results = []
    for hive, root in HIVES.items():
        try:
            with winreg.OpenKey(
                root, BLOCKED_PATH, 0, winreg.KEY_READ | winreg.KEY_WRITE | ACCESS
            ) as handle:
                if read_value(handle, clsid) is None:
                    results.append(f"not blocked: [{hive}] {clsid}  ({name_or_clsid})")
                else:
                    winreg.DeleteValue(handle, clsid)
                    results.append(f"unblocked: [{hive}] {clsid}  ({name_or_clsid})")
        except FileNotFoundError:
            results.append(f"not blocked: [{hive}] {clsid}  ({name_or_clsid})")
        except PermissionError:
            results.append(f"no permission (run as admin): [{hive}] {clsid}")
    return results
