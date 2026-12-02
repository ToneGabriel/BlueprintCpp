from datetime import datetime
from typing import Any

from PySide6.QtGui import QTextCharFormat, QColor, QTextCursor

from app.ui.common import ApplicationState, LoggerUIPacket, LogLevel
from app.ui.interfaces import ILogger, ILoggerManager


_COLORS = {
    LogLevel.ERROR:     QColor("red"),
    LogLevel.WARNING:   QColor("orange"),
    LogLevel.INFO:      QColor("blue"),
    LogLevel.TRACE:     QColor("gray")
}


class LoggerWrapper(ILogger):
    def __init__(self, name: str, uipacket: LoggerUIPacket):
        self._name = name
        self._uipacket = uipacket
        self._log_level = LogLevel.INFO

        self._manager_reference = None
    # __init__


    def __str__(self):
        return self._name
    # __str__


    # ===========================================================================
    # Setters
    # ===========================================================================
    def set_manager_reference(self, manager: ILoggerManager) -> None:
        self._manager_reference = manager
    # set_manager_reference


    # ===========================================================================
    # IState functionality
    # ===========================================================================
    def set_state(self, newState: ApplicationState) -> None:
        # logger will always be active

        match newState:
            case ApplicationState.INIT:
                pass
            case ApplicationState.OPEN:
                pass
            case ApplicationState.BUSY:
                pass
            case _:
                # should never reach
                self._manager_reference.log_message(self, f"Invalid state: {newState}", LogLevel.TRACE)
                return

        self._manager_reference.log_message(self, f"New state entered: {newState}", LogLevel.TRACE)
    # set_state


    # ===========================================================================
    # ILogger functionality
    # ===========================================================================
    def set_log_level(self, level: LogLevel) -> None:
        self._log_level = level
    # set_log_level


    def log_message(self, source: Any, message: str, level: LogLevel) -> None:
        if level <= self._log_level:
            timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

            cursor = self._uipacket.logger.textCursor()
            cursor.movePosition(QTextCursor.End)

            fmt = QTextCharFormat()
            fmt.setForeground(_COLORS[level])

            cursor.insertText(f"[{timestamp}] - {level} - {source} - {message}\n", fmt)
            self._uipacket.logger.setTextCursor(cursor)
    # _log_message


    def clear_logs(self) -> None:
        self._uipacket.logger.clear()
    # clear_logs

# LoggerWrapper
