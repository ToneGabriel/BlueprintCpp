from enum import Enum, Flag, auto
from dataclasses import dataclass
from typing import Any


__all__ = [
    "ApplicationState",
    "DisplayItemType",
    "DisplayItemData",
    "Visibility",
    "Indirection",
    "Boolean"
]


# ==============================================================================
class ApplicationState(Enum):
    INIT = auto()
    OPEN = auto()
    BUSY = auto()
# ApplicationState


# ==============================================================================
class DisplayItemType(Flag):
    # the order matters in appending tree items
    FOLDER      = auto()

    ENUM        = auto()
    INTERFACE   = auto()
    CLASS       = auto()

    INHERITANCE = auto()
    MEMBER      = auto()
    METHOD      = auto()

    PARAMETER   = auto()
# DisplayItemType


# ==============================================================================
@dataclass
class DisplayItemData:
    name: str
    itemType: DisplayItemType
    data: dict[str, Any]
# DisplayItemData


# ==============================================================================
class Visibility(Enum):
    PUBLIC      = auto()
    PROTECTED   = auto()
    PRIVATE     = auto()

    def __str__(self):
        return self.name.lower()
    # __str__


# ==============================================================================
class Indirection(Enum):
    NONE        = ""
    PPINTER     = "*"
    REFERENCE   = "&"
    UREFERENCE  = "&&"

    def __str__(self):
        return self.value
    # __str__


# ==============================================================================
class Boolean(Enum):
    TRUE    = True
    FALSE   = False

    def __str__(self):
        return str(self.value)
    # __str__
