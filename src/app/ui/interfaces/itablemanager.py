from abc import abstractmethod
from typing import Any

from app.ui.common import TreeReference
from .iloggermanager import ILoggerManager


class ITableManager(ILoggerManager):
    @abstractmethod
    def get_type_references(self) -> list[TreeReference]:...

# ITableManager
