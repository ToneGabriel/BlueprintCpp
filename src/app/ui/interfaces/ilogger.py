from abc import abstractmethod
from typing import Any

from .istate import IState
from app.ui.common import LogLevel


class ILogger(IState):

    @abstractmethod
    def log_message(self, source: Any, message: str, level: LogLevel) -> None:...

# ILogger
