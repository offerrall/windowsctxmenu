import winreg

from .utils import (
    ACCESS,
    BLOCKED_PATH,
    CLASSES,
    HIVES,
    SPECIAL_CLSIDS,
    TYPE_SUFFIX,
    delete_key_recursive,
    read_value,
    resolve_clsid,
    scope_bases,
)


def _find_child_name(root, shell_path, name):
    try:
        handle = winreg.OpenKey(root, shell_path, 0, winreg.KEY_READ | ACCESS)
    except FileNotFoundError:
        return None
    target = name.lower()
    try:
        i = 0
        while True:
            try:
                child = winreg.EnumKey(handle, i)
            except OSError:
                break
            i += 1
            if child.lower() == target:
                return child
            try:
                sub = winreg.OpenKey(handle, child, 0, winreg.KEY_READ | ACCESS)
            except OSError:
                continue
            try:
                for vname in ("", "MUIVerb"):
                    label = read_value(sub, vname)
                    if label and label.lower() == target:
                        return child
            finally:
                winreg.CloseKey(sub)
    finally:
        winreg.CloseKey(handle)
    return None


def _find_handler_name(root, base_path, name):
    try:
        handle = winreg.OpenKey(root, base_path, 0, winreg.KEY_READ | ACCESS)
    except FileNotFoundError:
        return None
    target = name.lower()
    try:
        i = 0
        while True:
            try:
                child = winreg.EnumKey(handle, i)
            except OSError:
                break
            i += 1
            if child.lower() == target:
                return child
    finally:
        winreg.CloseKey(handle)
    return None


def _remove(name, scope, kind):
    suffix = TYPE_SUFFIX[kind]
    results = []
    found_any = False
    for hive_name, root in HIVES.items():
        for base in scope_bases(root, scope):
            rel = base + "\\" + suffix
            reg_path = CLASSES + rel
            if kind == "handler":
                real = _find_handler_name(root, reg_path, name)
            else:
                real = _find_child_name(root, reg_path, name)
            if real is None:
                continue
            found_any = True
            full = reg_path + "\\" + real
            try:
                if delete_key_recursive(root, full):
                    results.append(f"deleted: [{hive_name}] {rel}\\{real}  ({name})")
            except PermissionError:
                results.append(
                    f"no permission (run as admin): [{hive_name}] {rel}\\{real}  ({name})"
                )
    if not found_any:
        results.append(f"not found: {name}  (scope={scope}, type={kind})")
    return results


def remove_shell(name, scope="all"):
    return _remove(name, scope, "shell")


def remove_handler(name, scope="all"):
    target = SPECIAL_CLSIDS.get(name.strip().lower(), name)
    return _remove(target, scope, "handler")


def remove_shellnew(key_path):
    results = []
    found_any = False
    for hive_name, root in HIVES.items():
        full = CLASSES + key_path + "\\ShellNew"
        try:
            winreg.CloseKey(winreg.OpenKey(root, full, 0, winreg.KEY_READ | ACCESS))
        except FileNotFoundError:
            continue
        found_any = True
        try:
            if delete_key_recursive(root, full):
                results.append(f"deleted ShellNew: [{hive_name}] {key_path}")
        except PermissionError:
            results.append(
                f"no permission (run as admin): [{hive_name}] {key_path}\\ShellNew"
            )
    if not found_any:
        results.append(f"not found: {key_path}\\ShellNew")
    return results


def block(name_or_clsid):
    clsid = resolve_clsid(name_or_clsid)
    if clsid is None:
        catalog = ", ".join(sorted(SPECIAL_CLSIDS))
        return [f"unknown CLSID: {name_or_clsid!r}. Pass a {{CLSID}} or: {catalog}."]
    results = []
    for hive_name, root in HIVES.items():
        try:
            with winreg.CreateKeyEx(
                root, BLOCKED_PATH, 0, winreg.KEY_READ | winreg.KEY_WRITE | ACCESS
            ) as handle:
                if read_value(handle, clsid) is not None:
                    results.append(f"already blocked: [{hive_name}] {clsid}  ({name_or_clsid})")
                else:
                    winreg.SetValueEx(handle, clsid, 0, winreg.REG_SZ, name_or_clsid)
                    results.append(f"blocked: [{hive_name}] {clsid}  ({name_or_clsid})")
        except PermissionError:
            results.append(f"no permission (run as admin): [{hive_name}] {clsid}  ({name_or_clsid})")
    return results
