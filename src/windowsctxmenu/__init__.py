__version__ = "1.0.0"

from .addmenu import add_handler, add_shell, unblock
from .contextmenu import block, remove_handler, remove_shell, remove_shellnew

__all__ = [
    "remove_shell",
    "remove_handler",
    "remove_shellnew",
    "block",
    "add_shell",
    "add_handler",
    "unblock",
]
