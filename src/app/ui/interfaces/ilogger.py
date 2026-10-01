from abc import abstractmethod
from typing import Any

from .istate import IState


class ILogger(IState):

    @abstractmethod
    def log_message(self, source: Any, message: str) -> None:...

    @abstractmethod
    def clear_logs(self) -> None:...

# ILogger
