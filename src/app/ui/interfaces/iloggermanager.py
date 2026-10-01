from abc import ABC, abstractmethod
from typing import Any


class ILoggerManager(ABC):

    @abstractmethod
    def log_message(self, source: Any, message: str) -> None:...

# ILoggerManager
