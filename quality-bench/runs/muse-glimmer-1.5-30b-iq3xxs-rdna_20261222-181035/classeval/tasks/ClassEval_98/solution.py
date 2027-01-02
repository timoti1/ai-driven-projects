
import xml.etree.ElementTree as ET
class XMLProcessor:
    def __init__(self, file_name): self.file_name=file_name; self.root=None
    def read_xml(self):
        self.root=ET.parse(self.file_name).getroot(); return self.root
    def write_xml(self, file_name):
        try:
            if self.root is None: self.read_xml()
            ET.ElementTree(self.root).write(file_name); return True
        except Exception: return False
    def process_xml_data(self, file_name): return self.write_xml(file_name)
    def find_element(self, element_name):
        if self.root is None: self.read_xml()
        return self.root.findall(f".//{element_name}")
