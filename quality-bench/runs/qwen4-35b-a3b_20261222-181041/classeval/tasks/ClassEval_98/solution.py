import xml.etree.ElementTree as ET


class XMLProcessor:
    """
    This is a class as XML files handler, including reading, writing, processing as well as finding elements in a XML file.
    """

    def __init__(self, file_name):
        """
        Initialize the XMLProcessor object with the given file name.
        """
        self.file_name = file_name
        self.root = None

    def read_xml(self):
        """
        Reads the XML file and returns the root element.
        """
        tree = ET.parse(self.file_name)
        self.root = tree.getroot()
        return self.root

    def write_xml(self, file_name):
        """
        Writes the XML data to the specified file.
        """
        if self.root is None:
            return False
        try:
            ET.ElementTree(self.root).write(file_name)
            return True
        except (OSError, IOError):
            return False

    def process_xml_data(self, file_name):
        """
        Modifies the data in XML elements and writes the updated XML data
        to a new file.
        """
        if self.root is None:
            return False
        try:
            for elem in self.root.iter():
                if elem.text:
                    elem.text = elem.text.strip()
            ET.ElementTree(self.root).write(file_name)
            return True
        except (OSError, IOError):
            return False

    def find_element(self, element_name):
        """
        Finds the XML elements with the specified name.
        """
        if self.root is None:
            return []
        return self.root.findall('.//' + element_name)