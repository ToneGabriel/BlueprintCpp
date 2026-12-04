from enum import Enum, Flag, auto
from dataclasses import dataclass
from typing import Any
from functools import total_ordering
from xml.etree import ElementTree

from PySide6.QtWidgets import QTreeWidgetItem
from PySide6.QtCore import Qt


__all__ = [
    "ApplicationState",
    "DisplayItemType",
    "DisplayItemData",
    "Visibility",
    "Indirection",
    "Boolean",
    "LogLevel",
    "TreeReference"
]


# ==============================================================================
class ApplicationState(Enum):
    INIT = auto()
    OPEN = auto()
    BUSY = auto()

    def __str__(self):
        return self.name
    # __str__
# ApplicationState


# ==============================================================================
@total_ordering
class LogLevel(Enum):
    ERROR   = auto()
    WARNING = auto()
    INFO    = auto()
    TRACE   = auto()

    def __str__(self):
        return self.name
    # __str__

    def __lt__(self, other):
        if not isinstance(other, LogLevel):
            return NotImplemented

        return self.value < other.value
    # __lt__
# LogLevel


# ==============================================================================
@total_ordering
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

    def __str__(self):
        return self.name
    # __str__

    def __lt__(self, other):
        if not isinstance(other, DisplayItemType):
            return NotImplemented

        return self.value < other.value
    # __lt__
# DisplayItemType


# ==============================================================================
class Visibility(Enum):
    PUBLIC      = auto()
    PROTECTED   = auto()
    PRIVATE     = auto()

    def __str__(self):
        return self.name.lower()
    # __str__
# Visibility


# ==============================================================================
class Indirection(Enum):
    NONE        = ""
    POINTER     = "*"
    REFERENCE   = "&"
    UREFERENCE  = "&&"

    def __str__(self):
        return self.value
    # __str__
# Indirection


# ==============================================================================
class Boolean(Enum):
    TRUE    = True
    FALSE   = False

    def __str__(self):
        return str(self.value)
    # __str__
# Boolean


# ==============================================================================
class TreeReference:
    def __init__(self, ref: QTreeWidgetItem):
        self._reference = ref
    # __init__


    def __str__(self):
        names = []
        current = self._reference

        while current is not None:
            names.append(current.data(0, Qt.UserRole).data.name)
            current = current.parent()

        names.append("")    # take root into account (places :: at the start of the namespace)
        return "::".join(reversed(names))
    # __str__


    def __eq__(self, other):
        if not isinstance(other, TreeReference):
            return NotImplemented

        return self._reference is other._reference
    # __eq__


    def __hash__(self):
        return hash(self._reference)
    # __hash__

# TreeReference


# ==============================================================================
@dataclass
class DisplayItemData:
    display_type:           DisplayItemType
    name:                   str
    description:            str
    internal_data_type:     TreeReference
    custom_data_type:       str
    default_value:          str
    visibility:             Visibility
    indirection:            Indirection
    virtual:                Boolean
    const:                  Boolean
    volatile:               Boolean
    immutable:              Boolean
    noexcept:               Boolean
    override:               Boolean
# DisplayItemData
