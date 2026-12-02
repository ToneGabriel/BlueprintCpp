import xml.etree.ElementTree as ET

def serialize_item(item: QTreeWidgetItem) -> ET.Element:

    data: DisplayItemData = item.data(
        0,
        Qt.ItemDataRole.UserRole
    )

    # Create XML element
    element = ET.Element(data.display_type.name)

    # Serialize properties as XML attributes
    element.set("name", data.name)
    element.set("description", data.description)
    element.set("custom_data_type", data.custom_data_type)
    element.set("virtual", str(data.virtual).lower())
    element.set("const", str(data.const).lower())

    # Recursively serialize children
    for i in range(item.childCount()):
        child_element = serialize_item(item.child(i))
        element.append(child_element)

    return element




def serialize_tree(tree: QTreeWidget) -> ET.ElementTree:

    root = ET.Element("project")

    invisible_root = tree.invisibleRootItem()

    for i in range(invisible_root.childCount()):
        root.append(
            serialize_item(invisible_root.child(i))
        )

    return ET.ElementTree(root)



xml_tree = serialize_tree(self.tree)

ET.indent(xml_tree, space="    ")

xml_tree.write(
    "project.xml",
    encoding="utf-8",
    xml_declaration=True
)
