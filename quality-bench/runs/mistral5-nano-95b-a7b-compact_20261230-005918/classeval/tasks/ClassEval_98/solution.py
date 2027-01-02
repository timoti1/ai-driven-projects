import xml.etree.ElementTree as ET


class XMLProcessor:
    """Read, write, process, and search XML documents."""

    def __init__(self, file_name):
        self.file_name = file_name
        self.root = None

    def read_xml(self):
        self.root = ET.parse(self.file_name).getroot()
        return self.root

    def write_xml(self, file_name):
        if self.root is None:
            self.read_xml()
        try:
            ET.ElementTree(self.root).write(file_name, encoding="utf-8", xml_declaration=True)
            return True
        except (OSError, ET.ParseError):
            return False

    def process_xml_data(self, file_name):
        if self.root is None:
            self.read_xml()
        for element in self.root.iter():
            if element.text is not None:
                element.text = element.text.strip()
            if element.tail is not None:
                element.tail = element.tail.strip()
        try:
            ET.ElementTree(self.root).write(file_name, encoding="utf-8", xml_declaration=True)
            return True
        except (OSError, ET.ParseError):
            return False

    def find_element(self, element_name):
        if self.root is None:
            self.read_xml()
        return list(self.root.iter(element_name))
