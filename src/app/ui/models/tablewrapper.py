from PySide6.QtCore import Qt
from PySide6.QtWidgets import (QTableWidget, QTableWidgetItem, QStyle, QTextEdit, QLineEdit, QComboBox, QLabel, QCompleter, QWidget)

from typing import Any, Type

from app.ui.common import DisplayItemType, ApplicationState, TableUIPacket, DisplayItemData, Visibility, Indirection, Boolean, LogLevel, TreeReference
from app.ui.interfaces import ITable, ITableManager


# ==============================================================================
_VISIBILITY_SET     = set(Visibility)
_INDIRECTION_SET    = set(Indirection)
_BOOLEAN_SET        = set(Boolean)


# ==============================================================================
class TableWrapper(ITable):
    def __init__(self, name: str, uipacket: TableUIPacket):
        self._name = name
        self._uipacket = uipacket

        self._manager_reference: ITableManager = None

        self._current_display_data: DisplayItemData = None
    # __init__


    def __str__(self):
        return self._name
    # __str__


    # ===========================================================================
    # Setters
    # ===========================================================================
    def set_manager_reference(self, manager: ITableManager) -> None:
        self._manager_reference = manager
    # set_manager_reference


    # ===========================================================================
    # IState functionality
    # ===========================================================================
    def set_state(self, newState: ApplicationState) -> None:
        match newState:
            case ApplicationState.INIT:
                self._uipacket.table.setEnabled(False)

            case ApplicationState.OPEN:
                self._uipacket.table.setEnabled(True)

            case ApplicationState.BUSY:
                self._uipacket.table.setEnabled(False)

            case _:
                # should never reach
                self._manager_reference.log_message(self, f"Invalid state: {newState}", LogLevel.TRACE)
                return

        self._manager_reference.log_message(self, f"New state entered: {newState}", LogLevel.TRACE)
    # set_state


    # ===========================================================================
    # ITable functionality
    # ===========================================================================
    def get_contents(self) -> DisplayItemData:
        ret = self._current_display_data

        match self._current_display_data.display_type:
            case DisplayItemType.FOLDER:
                ret.name                = self._get_line_table_row_data(1)

            case DisplayItemType.CLASS | DisplayItemType.INTERFACE | DisplayItemType.ENUM:
                ret.name                = self._get_line_table_row_data(1)
                ret.description         = self._get_text_table_row_data(2)

            case DisplayItemType.INHERITANCE:
                ret.name                = str(self._get_dropdown_table_row_data(1)) # transform type into text
                ret.internal_data_type  = self._get_dropdown_table_row_data(1)
                ret.custom_data_type    = self._get_line_table_row_data(2)
                ret.visibility          = self._get_dropdown_table_row_data(3)
                ret.virtual             = self._get_dropdown_table_row_data(4)

            case DisplayItemType.MEMBER:
                ret.name                = self._get_line_table_row_data(1)
                ret.description         = self._get_text_table_row_data(2)
                ret.visibility          = self._get_dropdown_table_row_data(3)
                ret.internal_data_type  = self._get_dropdown_table_row_data(4)
                ret.custom_data_type    = self._get_line_table_row_data(5)
                ret.indirection         = self._get_dropdown_table_row_data(6)
                ret.const               = self._get_dropdown_table_row_data(7)
                ret.volatile            = self._get_dropdown_table_row_data(8)
                ret.default_value       = self._get_line_table_row_data(9)

            case DisplayItemType.METHOD:
                ret.name                = self._get_line_table_row_data(1)
                ret.description         = self._get_text_table_row_data(2)
                ret.visibility          = self._get_dropdown_table_row_data(3)
                ret.internal_data_type  = self._get_dropdown_table_row_data(4)
                ret.custom_data_type    = self._get_line_table_row_data(5)
                ret.indirection         = self._get_dropdown_table_row_data(6)
                ret.const               = self._get_dropdown_table_row_data(7)
                ret.volatile            = self._get_dropdown_table_row_data(8)
                ret.immutable           = self._get_dropdown_table_row_data(9)
                ret.noexcept            = self._get_dropdown_table_row_data(10)
                ret.override            = self._get_dropdown_table_row_data(11)

            case DisplayItemType.PARAMETER:
                ret.name                = self._get_line_table_row_data(1)
                ret.description         = self._get_text_table_row_data(2)
                ret.internal_data_type  = self._get_dropdown_table_row_data(3)
                ret.custom_data_type    = self._get_line_table_row_data(4)
                ret.indirection         = self._get_dropdown_table_row_data(5)
                ret.const               = self._get_dropdown_table_row_data(6)
                ret.volatile            = self._get_dropdown_table_row_data(7)
                ret.default_value       = self._get_line_table_row_data(8)

            case _:
                # should never reach
                self._manager_reference.log_message(self, f"Cannot get data for: {self._current_display_data.display_type.name}")

        return ret
    # get_contents


    def display_contents(self, dataToDisplay: DisplayItemData) -> None:
        self._current_display_data = dataToDisplay

        typeReferenceSet = self._manager_reference.get_type_references()

        match dataToDisplay.display_type:
            case DisplayItemType.FOLDER:
                self._initialise_table_row_count(2)

                self._create_line_table_row(0,      "Overview",             str(dataToDisplay.display_type), True)
                self._create_line_table_row(1,      "Name",                 dataToDisplay.name)

            case DisplayItemType.CLASS | DisplayItemType.INTERFACE | DisplayItemType.ENUM:
                self._initialise_table_row_count(3)

                self._create_line_table_row(0,      "Overview",             str(dataToDisplay.display_type), True)
                self._create_line_table_row(1,      "Name",                 dataToDisplay.name)
                self._create_text_table_row(2,      "Description",          dataToDisplay.description)

            case DisplayItemType.INHERITANCE:
                self._initialise_table_row_count(5)

                self._create_line_table_row(0,      "Overview",             str(dataToDisplay.display_type),    True)
                self._create_dropdown_table_row(1,  "Type",                 dataToDisplay.internal_data_type,   typeReferenceSet,   True)
                self._create_line_table_row(2,      "Custom Type",          dataToDisplay.custom_data_type)
                self._create_dropdown_table_row(3,  "Visibility",           dataToDisplay.visibility,           _VISIBILITY_SET,    False)
                self._create_dropdown_table_row(4,  "Is Virtual",           dataToDisplay.virtual,              _BOOLEAN_SET,       False)

            case DisplayItemType.MEMBER:
                self._initialise_table_row_count(10)

                self._create_line_table_row(0,      "Overview",             str(dataToDisplay.display_type), True)
                self._create_line_table_row(1,      "Name",                 dataToDisplay.name)
                self._create_text_table_row(2,      "Description",          dataToDisplay.description)
                self._create_dropdown_table_row(3,  "Visibility",           dataToDisplay.visibility,           _VISIBILITY_SET,    False)
                self._create_dropdown_table_row(4,  "Type",                 dataToDisplay.internal_data_type,   typeReferenceSet,   True)
                self._create_line_table_row(5,      "Custom Type",          dataToDisplay.custom_data_type)
                self._create_dropdown_table_row(6,  "Indirection",          dataToDisplay.indirection,          _INDIRECTION_SET,   False)
                self._create_dropdown_table_row(7,  "Is Const",             dataToDisplay.const,                _BOOLEAN_SET,       False)
                self._create_dropdown_table_row(8,  "Is Volatile",          dataToDisplay.volatile,             _BOOLEAN_SET,       False)
                self._create_line_table_row(9,      "Default Value",        dataToDisplay.default_value)

            case DisplayItemType.METHOD:
                self._initialise_table_row_count(12)

                self._create_line_table_row(0,      "Overview",             str(dataToDisplay.display_type), True)
                self._create_line_table_row(1,      "Name",                 dataToDisplay.name)
                self._create_text_table_row(2,      "Description",          dataToDisplay.description)
                self._create_dropdown_table_row(3,  "Visibility",           dataToDisplay.visibility,           _VISIBILITY_SET,    False)
                self._create_dropdown_table_row(4,  "Return Type",          dataToDisplay.internal_data_type,   typeReferenceSet,   True)
                self._create_line_table_row(5,      "Return Custom Type",   dataToDisplay.custom_data_type)
                self._create_dropdown_table_row(6,  "Return Indirection",   dataToDisplay.indirection,          _INDIRECTION_SET,   False)
                self._create_dropdown_table_row(7,  "Return Is Const",      dataToDisplay.const,                _BOOLEAN_SET,       False)
                self._create_dropdown_table_row(8,  "Return Is Volatile",   dataToDisplay.volatile,             _BOOLEAN_SET,       False)
                self._create_dropdown_table_row(9,  "Is Immutable",         dataToDisplay.immutable,            _BOOLEAN_SET,       False)
                self._create_dropdown_table_row(10, "Is Noexcept",          dataToDisplay.noexcept,             _BOOLEAN_SET,       False)
                self._create_dropdown_table_row(11, "Is Overriden",         dataToDisplay.override,             _BOOLEAN_SET,       False)

            case DisplayItemType.PARAMETER:
                self._initialise_table_row_count(9)

                self._create_line_table_row(0,      "Overview",             str(dataToDisplay.display_type), True)
                self._create_line_table_row(1,      "Name",                 dataToDisplay.name)
                self._create_text_table_row(2,      "Description",          dataToDisplay.description)
                self._create_dropdown_table_row(3,  "Type",                 dataToDisplay.internal_data_type,   typeReferenceSet,   True)
                self._create_line_table_row(4,      "Custom Type",          dataToDisplay.custom_data_type)
                self._create_dropdown_table_row(5,  "Indirection",          dataToDisplay.indirection,          _INDIRECTION_SET,   False)
                self._create_dropdown_table_row(6,  "Is Const",             dataToDisplay.const,                _BOOLEAN_SET,       False)
                self._create_dropdown_table_row(7,  "Is Volatile",          dataToDisplay.volatile,             _BOOLEAN_SET,       False)
                self._create_line_table_row(8,      "Default Value",        dataToDisplay.default_value)

            case _:
                # should never reach
                self._initialise_table_row_count(0)
                self._manager_reference.log_message(self, f"Cannot display data for: {dataToDisplay.display_type.name}")
                return
    # display_contents


    def clear(self) -> None:
        self._initialise_table_row_count(0)
    # clear


    # ===========================================================================
    # Helpers
    # ===========================================================================
    def _initialise_table_row_count(self, count: int) -> None:
        self._uipacket.table.clearContents()
        self._uipacket.table.setRowCount(0) # force proper table cell resize
        self._uipacket.table.setRowCount(count)
    # _initialise_table_row_count


    def _create_text_table_row(self, row: int, title: str, dataToSet: str) -> None:
        label = QLabel(" " + title + " ")
        textEditor = QTextEdit(dataToSet)

        self._uipacket.table.setRowHeight(row, 150)
        self._uipacket.table.setCellWidget(row, 0, label)
        self._uipacket.table.setCellWidget(row, 1, textEditor)
    # _create_text_table_row


    def _get_text_table_row_data(self, row: int) -> str:
        text: QTextEdit = self._get_table_row_widget(row, QTextEdit)
        return text.toPlainText()
    # _get_text_table_row_data


    def _create_line_table_row(self, row: int, title: str, dataToSet: str, readonly: bool = False) -> None:
        label = QLabel(" " + title + " ")
        lineEditor = QLineEdit(dataToSet)

        lineEditor.setReadOnly(readonly)

        self._uipacket.table.setCellWidget(row, 0, label)
        self._uipacket.table.setCellWidget(row, 1, lineEditor)
    # _create_line_table_row


    def _get_line_table_row_data(self, row: int) -> str:
        line: QLineEdit = self._get_table_row_widget(row, QLineEdit)
        return line.text()
    # _get_line_table_row_data


    def _create_dropdown_table_row(self, row: int, title: str, dataToSet: Any, items: set[Any], isSearchable: bool = False) -> None:
        label = QLabel(" " + title + " ")
        dropdown = QComboBox()

        if isSearchable:
            dropdown.setEditable(True)
            completer = dropdown.completer()
            completer.setCompletionMode(QCompleter.PopupCompletion)   # show all matches in a popup list
            completer.setFilterMode(Qt.MatchContains)                 # match substring anywhere in the text
            completer.setCaseSensitivity(Qt.CaseInsensitive)

        for val in items:
            dropdown.addItem(str(val), val)

        index = dropdown.findData(dataToSet)
        dropdown.setCurrentIndex(index)

        self._uipacket.table.setCellWidget(row, 0, label)
        self._uipacket.table.setCellWidget(row, 1, dropdown)
    # _create_dropdown_table_row


    def _get_dropdown_table_row_data(self, row: int) -> Any:
        dropdown: QComboBox = self._get_table_row_widget(row, QComboBox)
        return dropdown.currentData()
    # _get_dropdown_table_row_data


    def _get_table_row_widget(self, row: int, wtype: type) -> QWidget | None:
        widget = self._uipacket.table.cellWidget(row, 1)

        if not isinstance(widget, wtype):
            return

        return widget
    # _get_table_row_widget

# TableWrapper
