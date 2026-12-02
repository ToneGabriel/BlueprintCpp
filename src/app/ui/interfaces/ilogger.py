from abc import abstractmethod
from typing import Any

from .istate import IState
from app.ui.common import LogLevel


class ILogger(IState):

    @abstractmethod
    def set_log_level(self, level: LogLevel) -> None:...

    @abstractmethod
    def log_message(self, source: Any, message: str, level: LogLevel) -> None:...

    @abstractmethod
    def clear_logs(self) -> None:...

# ILogger
