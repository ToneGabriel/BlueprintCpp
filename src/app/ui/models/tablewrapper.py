from PySide6.QtCore import Qt
from PySide6.QtWidgets import (QTableWidget, QTableWidgetItem, QStyle, QTextEdit, QLineEdit, QComboBox, QLabel, QCompleter)

from typing import Any, Type

from app.ui.common import DisplayItemType, ApplicationState, TableUIPacket, DisplayItemData, Visibility, Indirection, Boolean
from app.ui.interfaces import ITable, ITableManager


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
                self._manager_reference.log_message(self, f"Invalid state: {newState.name}")
    # set_state


    # ===========================================================================
    # ITable functionality
    # ===========================================================================
    def get_contents(self) -> DisplayItemData:
        ret = self._current_display_data

        match self._current_display_data.itemType:
            case DisplayItemType.FOLDER:
                ret.name =  self._get_line_table_row_data(0)

            case DisplayItemType.CLASS | DisplayItemType.INTERFACE | DisplayItemType.ENUM:
                ret.name =  self._get_line_table_row_data(0)

                ret.data["description"] = self._get_text_table_row_data(1)

            case DisplayItemType.INHERITANCE:
                ret.name =  self._get_dropdown_table_row_data(0)

                ret.data["type"]        = self._get_dropdown_table_row_data(0)                
                ret.data["visibility"]  = self._get_dropdown_table_row_data(1)
                ret.data["virtual"]     = self._get_dropdown_table_row_data(2)

            case DisplayItemType.MEMBER:
                ret.name =  self._get_line_table_row_data(0)

                ret.data["description"] = self._get_text_table_row_data(1)
                ret.data["visibility"]  = self._get_dropdown_table_row_data(2)
                ret.data["type"]        = self._get_dropdown_table_row_data(3)
                ret.data["indirection"] = self._get_dropdown_table_row_data(4)
                ret.data["const"]       = self._get_dropdown_table_row_data(5)
                ret.data["volatile"]    = self._get_dropdown_table_row_data(6)
                ret.data["default"]     = self._get_line_table_row_data(7)

            case DisplayItemType.METHOD:
                ret.name =  self._get_line_table_row_data(0)

                ret.data["description"] = self._get_text_table_row_data(1)
                ret.data["visibility"]  = self._get_dropdown_table_row_data(2)
                ret.data["type"]        = self._get_dropdown_table_row_data(3)
                ret.data["indirection"] = self._get_dropdown_table_row_data(4)
                ret.data["const"]       = self._get_dropdown_table_row_data(5)
                ret.data["volatile"]    = self._get_dropdown_table_row_data(6)
                ret.data["immutable"]   = self._get_dropdown_table_row_data(7)
                ret.data["noexcept"]    = self._get_dropdown_table_row_data(8)
                ret.data["override"]    = self._get_dropdown_table_row_data(9)

            case DisplayItemType.PARAMETER:
                ret.name =  self._get_line_table_row_data(0)

                ret.data["description"] = self._get_text_table_row_data(1)
                ret.data["type"]        = self._get_dropdown_table_row_data(2)
                ret.data["indirection"] = self._get_dropdown_table_row_data(3)
                ret.data["const"]       = self._get_dropdown_table_row_data(4)
                ret.data["volatile"]    = self._get_dropdown_table_row_data(5)
                ret.data["default"]     = self._get_line_table_row_data(6)

            case _:
                self._manager_reference.log_message(self, f"Cannot get data for: {self._current_display_data.itemType.name}")

        return ret
    # get_contents


    def display_contents(self, dataToDisplay: DisplayItemData) -> None:
        self._current_display_data = dataToDisplay

        namespaces = self._manager_reference.get_namespaces()

        match dataToDisplay.itemType:
            case DisplayItemType.FOLDER:
                self._initialise_table_row_count(1)
                self._create_line_table_row(0, "Name", dataToDisplay.name)

            case DisplayItemType.CLASS | DisplayItemType.INTERFACE | DisplayItemType.ENUM:
                self._initialise_table_row_count(2)

                self._create_line_table_row(0,  "Name",         dataToDisplay.name)
                self._create_text_table_row(1,  "Description",  dataToDisplay.data.get("description"))

            case DisplayItemType.INHERITANCE:
                self._initialise_table_row_count(3)

                self._create_dropdown_table_row(0, True,    "Type",         namespaces,         dataToDisplay.data.get("type"))
                self._create_dropdown_table_row(1, False,   "Visibility",   list(Visibility),   dataToDisplay.data.get("visibility"))
                self._create_dropdown_table_row(2, False,   "Is Virtual",   list(Boolean),      dataToDisplay.data.get("virtual"))

            case DisplayItemType.MEMBER:
                self._initialise_table_row_count(8)

                self._create_line_table_row(0,              "Name",                             dataToDisplay.name)
                self._create_text_table_row(1,              "Description",                      dataToDisplay.data.get("description"))
                self._create_dropdown_table_row(2, False,   "Visibility",   list(Visibility),   dataToDisplay.data.get("visibility"))
                self._create_dropdown_table_row(3, True,    "Type",         namespaces,         dataToDisplay.data.get("type"))
                self._create_dropdown_table_row(4, False,   "Indirection",  list(Indirection),  dataToDisplay.data.get("indirection"))
                self._create_dropdown_table_row(5, False,   "Is Const",     list(Boolean),      dataToDisplay.data.get("const"))
                self._create_dropdown_table_row(6, False,   "Is Volatile",  list(Boolean),      dataToDisplay.data.get("volatile"))
                self._create_line_table_row(7,              "Default Value",                    dataToDisplay.data.get("default"))

            case DisplayItemType.METHOD:
                self._initialise_table_row_count(10)

                self._create_line_table_row(0,              "Name",                                     dataToDisplay.name)
                self._create_text_table_row(1,              "Description",                              dataToDisplay.data.get("description"))
                self._create_dropdown_table_row(2, False,   "Visibility",           list(Visibility),   dataToDisplay.data.get("visibility"))
                self._create_dropdown_table_row(3, True,    "Return Type",          namespaces,         dataToDisplay.data.get("type"))
                self._create_dropdown_table_row(4, False,   "Return Indirection",   list(Indirection),  dataToDisplay.data.get("indirection"))
                self._create_dropdown_table_row(5, False,   "Return Is Const",      list(Boolean),      dataToDisplay.data.get("const"))
                self._create_dropdown_table_row(6, False,   "Return Is Volatile",   list(Boolean),      dataToDisplay.data.get("volatile"))
                self._create_dropdown_table_row(7, False,   "Is Immutable",         list(Boolean),      dataToDisplay.data.get("immutable"))
                self._create_dropdown_table_row(8, False,   "Is Noexcept",          list(Boolean),      dataToDisplay.data.get("noexcept"))
                self._create_dropdown_table_row(9, False,   "Is Overriden",         list(Boolean),      dataToDisplay.data.get("override"))

            case DisplayItemType.PARAMETER:
                self._initialise_table_row_count(7)

                self._create_line_table_row(0,              "Name",                             dataToDisplay.name)
                self._create_text_table_row(1,              "Description",                      dataToDisplay.data.get("description"))
                self._create_dropdown_table_row(2, True,    "Type",         namespaces,         dataToDisplay.data.get("type"))
                self._create_dropdown_table_row(3, False,   "Indirection",  list(Indirection),  dataToDisplay.data.get("indirection"))
                self._create_dropdown_table_row(4, False,   "Is Const",     list(Boolean),      dataToDisplay.data.get("const"))
                self._create_dropdown_table_row(5, False,   "Is Volatile",  list(Boolean),      dataToDisplay.data.get("volatile"))
                self._create_line_table_row(6,              "Default Value",                    dataToDisplay.data.get("default"))

            case _:
                self._initialise_table_row_count(0)
                self._manager_reference.log_message(self, f"Cannot display data for: {dataToDisplay.itemType.name}")
    # display_contents


    def clear(self) -> None:
        self._clear_table_contents()
    # clear


    # ===========================================================================
    # Helpers
    # ===========================================================================
    def _initialise_table_row_count(self, count: int) -> None:
        if self._uipacket.table.rowCount() > 0:
            self._clear_table_contents()

        self._uipacket.table.setRowCount(count)
    # _initialise_table_row_count


    def _clear_table_contents(self) -> None:
        self._uipacket.table.clearContents()
        self._uipacket.table.setRowCount(0)
    # _clear_table_contents


    def _create_text_table_row(self, row: int, title: str, dataToSet: str) -> None:
        label = QLabel(" " + title + " ")
        textEditor = QTextEdit(dataToSet)

        self._uipacket.table.setRowHeight(row, 150)
        self._uipacket.table.setCellWidget(row, 0, label)
        self._uipacket.table.setCellWidget(row, 1, textEditor)
    # _create_text_table_row


    def _get_text_table_row_data(self, row: int) -> str:
        textEditor: QTextEdit = self._uipacket.table.cellWidget(row, 1)

        if not isinstance(textEditor, QTextEdit):
            return

        return textEditor.toPlainText()
    # _get_text_table_row_data


    def _create_line_table_row(self, row: int, title: str, dataToSet: str) -> None:
        label = QLabel(" " + title + " ")
        lineEditor = QLineEdit(dataToSet)

        self._uipacket.table.setCellWidget(row, 0, label)
        self._uipacket.table.setCellWidget(row, 1, lineEditor)
    # _create_line_table_row


    def _get_line_table_row_data(self, row: int) -> str:
        lineEditor: QLineEdit = self._uipacket.table.cellWidget(row, 1)

        if not isinstance(lineEditor, QLineEdit):
            return

        return lineEditor.text()
    # _get_line_table_row_data


    def _create_dropdown_table_row(self, row, isSearchable: bool, title: str, items: list[Any], dataToSet: str):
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
        dropdown: QComboBox = self._uipacket.table.cellWidget(row, 1)

        if not isinstance(dropdown, QComboBox):
            return

        return dropdown.currentData()
    # _get_dropdown_table_row_data

# TableWrapper
