from PySide6.QtCore import Qt, QSignalBlocker
from PySide6.QtWidgets import (QTreeWidgetItem, QTreeWidget, QTreeWidgetItemIterator, QStyle, QMenu, QAbstractItemView)

import sys, time
from enum import Enum, Flag, auto
from typing import Any, Type

from app.ui.common import DisplayItemType, DisplayItemData, ApplicationState, TreeUIPacket, Visibility, Indirection, Boolean, TreeReference, LogLevel
from app.ui.interfaces import (ITree, ITreeManager)


# ==============================================================================
_TREE_ITEM_ICON_STYLE_MAP = {
    DisplayItemType.FOLDER:         QStyle.SP_DirIcon,
    DisplayItemType.ENUM:           QStyle.SP_FileIcon,
    DisplayItemType.INTERFACE:      QStyle.SP_FileIcon,
    DisplayItemType.CLASS:          QStyle.SP_FileIcon,
    DisplayItemType.INHERITANCE:    QStyle.SP_FileIcon, # TODO: change
    DisplayItemType.MEMBER:         QStyle.SP_TitleBarNormalButton,
    DisplayItemType.METHOD:         QStyle.SP_ToolBarHorizontalExtensionButton,
    DisplayItemType.PARAMETER:      QStyle.SP_TitleBarNormalButton
}


# ==============================================================================
_INT_MIN = -sys.maxsize - 1
_INT_MAX = sys.maxsize


# ==============================================================================
class _DataNode:
    def __init__(self, data: DisplayItemData = None):
        self.data: DisplayItemData | None = data
        self.parent: _DataNode | None = None
        self.children: list[_DataNode] = []
    # __init__

# _DataNode


# ==============================================================================
class TreeWrapper(ITree):
    def __init__(self, name: str, uipacket: TreeUIPacket):
        self._name = name
        self._uipacket = uipacket
        self._tree_menu = QMenu(self._uipacket.tree)

        self._manager_reference: ITreeManager = None

        self._reference_set: set[TreeReference] = set()
        self._root_data_node: _DataNode = _DataNode(self._create_default_tree_item_data(DisplayItemType.FOLDER, "ROOT"))
        self._hard_refresh_flag: bool = False

        # initialization
        self._uipacket.tree.setSelectionMode(QAbstractItemView.SelectionMode.ExtendedSelection)
        self._uipacket.tree.setContextMenuPolicy(Qt.CustomContextMenu)
        self._uipacket.tree.invisibleRootItem().setData(0, Qt.UserRole, self._root_data_node)
        self._uipacket.tree.customContextMenuRequested.connect(self._show_tree_context_menu)
        self._uipacket.tree.currentItemChanged.connect(self._on_tree_item_changed)

        self._uipacket.pushButtonUp.clicked.connect(self._move_tree_object_up)
        self._uipacket.pushButtonUp.setIcon(self._uipacket.tree.style().standardIcon(QStyle.SP_ArrowUp))

        self._uipacket.pushButtonDown.clicked.connect(self._move_tree_object_down)
        self._uipacket.pushButtonDown.setIcon(self._uipacket.tree.style().standardIcon(QStyle.SP_ArrowDown))

        createSubmenu = self._tree_menu.addMenu("Create...")

        createSubmenu.addAction("Folder",       self._create_folder_tree_object)
        createSubmenu.addAction("Class",        self._create_class_tree_object)
        createSubmenu.addAction("Interface",    self._create_interface_tree_object)
        createSubmenu.addAction("Enum",         self._create_enum_tree_object)
        createSubmenu.addAction("Inheritance",  self._create_inheritance_tree_object)
        createSubmenu.addAction("Member",       self._create_member_tree_object)
        createSubmenu.addAction("Method",       self._create_method_tree_object)
        createSubmenu.addAction("Parameter",    self._create_parameter_tree_object)

        self._tree_menu.addAction("Delete", self._delete_tree_object)
        self._tree_menu.addAction("Copy", None)     # TODO: implement
        self._tree_menu.addAction("Paste", None)    # TODO: implement
    # __init__


    def __str__(self):
        return self._name
    # __str__


    # ===========================================================================
    # Setters
    # ===========================================================================
    def set_manager_reference(self, manager) -> None:
        self._manager_reference = manager
    # set_manager_reference


    # ===========================================================================
    # IState functionality
    # ===========================================================================
    def set_state(self, newState: ApplicationState) -> None:
        match newState:
            case ApplicationState.INIT:
                self._uipacket.tree.setEnabled(False)
                self._uipacket.treeOptionsWidget.setEnabled(False)

            case ApplicationState.OPEN:
                self._uipacket.tree.setEnabled(True)
                self._uipacket.treeOptionsWidget.setEnabled(True)

            case ApplicationState.BUSY:
                self._uipacket.tree.setEnabled(False)
                self._uipacket.treeOptionsWidget.setEnabled(False)

            case _:
                # should never reach
                self._manager_reference.log_message(self, f"Invalid state: {newState}", LogLevel.TRACE)
                return

        self._manager_reference.log_message(self, f"New state entered: {newState}", LogLevel.TRACE)
    # set_state


    # ===========================================================================
    # ITree functionality
    # ===========================================================================
    def create_root(self, name: str) -> None:
        self._create_tree_object(name,
                                 DisplayItemType.FOLDER,
                                 DisplayItemType.FOLDER,
                                 True
                                 )
    # create_root


    def clear(self) -> None:
        self._uipacket.tree.clear()
    # clear_tree


    def refresh(self) -> None:
        current = self._uipacket.tree.currentItem()
        root = self._uipacket.tree.invisibleRootItem()

        self._uipacket.tree.setCurrentItem(root)
        self._refresh_tree_recursive(root)
        self._uipacket.tree.setCurrentItem(current)

        self._hard_refresh_flag = False
    # refresh


    def get_type_references(self) -> list[TreeReference]:
        return list(self._reference_set)
    # get_type_references


    # ===========================================================================
    # Helpers
    # ===========================================================================
    def _show_tree_context_menu(self, position) -> None:
        self._tree_menu.exec(self._uipacket.tree.mapToGlobal(position))
    # _show_tree_context_menu


    def _create_folder_tree_object(self) -> None:
        self._create_tree_object("NewFolder",
                                 DisplayItemType.FOLDER,
                                 DisplayItemType.FOLDER
                                 )
    # _create_folder_tree_object


    def _create_class_tree_object(self) -> None:
        self._create_tree_object("NewClass",
                                 DisplayItemType.CLASS,
                                 DisplayItemType.FOLDER
                                 )
    # _create_class_tree_object


    def _create_interface_tree_object(self) -> None:
        self._create_tree_object("NewInterface",
                                 DisplayItemType.INTERFACE,
                                 DisplayItemType.FOLDER
                                 )
    # _create_interface_tree_object


    def _create_enum_tree_object(self) -> None:
        self._create_tree_object("NewEnum",
                                 DisplayItemType.ENUM,
                                 DisplayItemType.FOLDER
                                 )
    # _create_enum_tree_object


    def _create_inheritance_tree_object(self) -> None:
        self._create_tree_object("NewInheritance",
                                 DisplayItemType.INHERITANCE,
                                 DisplayItemType.CLASS | DisplayItemType.INTERFACE
                                 )
    # _create_inheritance_tree_object


    def _create_member_tree_object(self) -> None:
        self._create_tree_object("NewMember",
                                 DisplayItemType.MEMBER,
                                 DisplayItemType.CLASS
                                 )
    # _create_member_tree_object


    def _create_method_tree_object(self) -> None:
        self._create_tree_object("NewMethod",
                                 DisplayItemType.METHOD,
                                 DisplayItemType.CLASS | DisplayItemType.INTERFACE
                                 )
    # _create_method_tree_object


    def _create_parameter_tree_object(self) -> None:
        self._create_tree_object("NewParameter",
                                 DisplayItemType.PARAMETER,
                                 DisplayItemType.METHOD
                                 )
    # _create_parameter_tree_object


    def _move_tree_object_up(self) -> None:
        self._move_tree_object(-1)
    # _move_tree_object_up


    def _move_tree_object_down(self) -> None:
        self._move_tree_object(1)
    # _move_tree_object_down


    def _move_tree_object_first(self) -> None:
        self._move_tree_object(_INT_MIN)
    # _move_tree_object_first


    def _move_tree_object_last(self) -> None:
        self._move_tree_object(_INT_MAX)
    # _move_tree_object_last


    def _create_tree_object(self,
                            itemName: str,
                            itemType: DisplayItemType,
                            parentRequiredType: DisplayItemType,
                            isRootLevel: bool = False
    ) -> None:
        currentItem = self._uipacket.tree.currentItem()
        if currentItem is None or isRootLevel:
            currentItem = self._uipacket.tree.invisibleRootItem()

        currentItemData: DisplayItemData = currentItem.data(0, Qt.UserRole).data
        currentItemType = currentItemData.display_type

        if currentItemType is not None and currentItemType not in parentRequiredType:
            self._manager_reference.log_message(self, f"Cannot create object of type: {itemType} under object of type: {currentItemType}", LogLevel.ERROR)
            return

        itemDataNode = _DataNode(self._create_default_tree_item_data(itemType, itemName))
        item = QTreeWidgetItem([itemName])
        item.setFlags(item.flags()) # not added Qt.ItemIsEditable
        item.setIcon(0, self._uipacket.tree.style().standardIcon(_TREE_ITEM_ICON_STYLE_MAP[itemType]))
        item.setData(0, Qt.UserRole, itemDataNode)

        if itemType in DisplayItemType.CLASS | DisplayItemType.INTERFACE | DisplayItemType.ENUM:
            self._register_reference(item)

        # append the item at the end of the same type sublist
        indexToInsert = currentItem.childCount()
        for i in range(currentItem.childCount()):
            currentItemChildDataNode: _DataNode = currentItem.child(i).data(0, Qt.UserRole)
            if currentItemChildDataNode.data.display_type > itemType:
                indexToInsert = i
                break

        currentItem.insertChild(indexToInsert, item)
        currentItem.setExpanded(True)
        self._uipacket.tree.setCurrentItem(item)
    # _create_tree_object


    def _delete_tree_object(self) -> None:
        self._delete_tree_object_recursive(self._uipacket.tree.currentItem())
        self._hard_refresh_flag = True
    # _delete_tree_object


    def _delete_tree_object_recursive(self, item: QTreeWidgetItem) -> None:
        if item is None:
            return

        while item.childCount() > 0:
            child = item.child(0)
            self._delete_tree_object_recursive(child)

        parent = item.parent()
        itemDataNode: _DataNode = item.data(0, Qt.UserRole)

        if parent:
            self._manager_reference.log_message(self, f"Deleting object: {itemDataNode.data.name}")
            self._unregister_reference(item)
            parent.removeChild(item)
        else:
            self._manager_reference.log_message(self, f"Cannot delete object: {itemDataNode.data.name}", LogLevel.ERROR)
    # _delete_tree_object_recursive


    def _move_tree_object(self, offset: int) -> None:
        item = self._uipacket.tree.currentItem()
        if item is None:
            return

        parent = item.parent()
        if parent is None:
            return  # top-level item

        index = parent.indexOfChild(item)
        itemDataNode: _DataNode = item.data(0, Qt.UserRole)

        # block signals to tree so that item change callback is not executed
        with QSignalBlocker(self._uipacket.tree):
            parent.takeChild(index)

            # move within the same type sublist
            while (offset > 0 and index < parent.childCount()
                and parent.child(index).data(0, Qt.UserRole).data.display_type == itemDataNode.data.display_type):
                index += 1
                offset -= 1

            while (offset < 0 and index > 0
                and parent.child(index - 1).data(0, Qt.UserRole).data.display_type == itemDataNode.data.display_type):
                index -= 1
                offset += 1

            parent.insertChild(index, item)
            self._uipacket.tree.setCurrentItem(item)
    # _move_tree_object


    def _on_tree_item_changed(self, currentItem: QTreeWidgetItem, previousItem: QTreeWidgetItem) -> None:
        # Save data for previous item
        if previousItem:
            previousItemData = self._manager_reference.get_table_contents()
            previousItem.data(0, Qt.UserRole).data = previousItemData
            previousItem.setText(0, previousItemData.name)

        # Show data on current item
        if currentItem:
            currentItemData: DisplayItemData = currentItem.data(0, Qt.UserRole).data
            self._manager_reference.display_table_contents(currentItemData)
    # _on_tree_item_changed


    def _print_data_tree(self, node: _DataNode, level: int = 0) -> None:
        print("  " * level + str(node.data.name))

        for child in node.children:
            self._print_data_tree(child, level + 1)
    # _print_data_tree


    def _refresh_tree_recursive(self, item: QTreeWidgetItem) -> None:
        itemDataNode: _DataNode = item.data(0, Qt.UserRole)
        itemDataNode.parent = None
        itemDataNode.children.clear()

        self._manager_reference.log_message(self, f"Refreshing item: {itemDataNode.data.name}", LogLevel.TRACE)

        # Force data update
        if self._hard_refresh_flag:
            self._uipacket.tree.setCurrentItem(item)

        # Set data node parent and children
        if item.parent():
            itemDataNode.parent = item.parent().data(0, Qt.UserRole)

        # Process children
        for i in range(item.childCount()):
            itemDataNode.children.append(item.child(i).data(0, Qt.UserRole))
            self._refresh_tree_recursive(item.child(i))
    # _refresh_tree_recursive


    def _register_reference(self, item: QTreeWidgetItem) -> None:
        self._reference_set.add(TreeReference(item))
    # _register_reference


    def _unregister_reference(self, item: QTreeWidgetItem) -> None:
        self._reference_set.discard(TreeReference(item))
    # _unregister_reference


    def _create_default_tree_item_data(self,
                                       itemType: DisplayItemType,
                                       itemName: str) -> DisplayItemData:

        return DisplayItemData(display_type=itemType,
                               name=itemName,
                               description="",
                               internal_data_type=TreeReference(None),
                               custom_data_type="",
                               default_value="",
                               visibility=Visibility.PUBLIC,
                               indirection=Indirection.NONE,
                               virtual=Boolean.FALSE,
                               const=Boolean.FALSE,
                               volatile=Boolean.FALSE,
                               immutable=Boolean.FALSE,
                               noexcept=Boolean.FALSE,
                               override=Boolean.FALSE)
    # _create_default_tree_item_data

# TreeWrapper
