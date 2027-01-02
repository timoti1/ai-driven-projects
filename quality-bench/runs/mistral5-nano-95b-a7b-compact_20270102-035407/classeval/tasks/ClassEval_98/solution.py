import xml.etree.ElementTree as ET


class XMLProcessor:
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
            self.root.getroottree().write(file_name, encoding='utf-8', xml_declaration=True) if hasattr(self.root, 'getroottree') else ET.ElementTree(self.root).write(file_name, encoding='utf-8', xml_declaration=True)
            return True
        except (OSError, ET.ParseError):
            return False

    def process_xml_data(self, file_name):
        return self.write_xml(file_name)

    def find_element(self, element_name):
        if self.root is None:
            self.read_xml()
        return self.root.findall('.//' + element_name)
