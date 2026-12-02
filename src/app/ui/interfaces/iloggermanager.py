from abc import ABC, abstractmethod
from typing import Any
from app.ui.common import LogLevel


class ILoggerManager(ABC):

    @abstractmethod
    def log_message(self, source: Any, message: str, level: LogLevel = LogLevel.INFO) -> None:...

# ILoggerManager
