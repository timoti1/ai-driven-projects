import xml.etree.ElementTree as ET
class XMLProcessor:
    def __init__(self, file_name): self.file_name=file_name; self.root=None
    def read_xml(self):
        self.root=ET.parse(self.file_name).getroot(); return self.root
    def write_xml(self, file_name):
        try: ET.ElementTree(self.root if self.root is not None else ET.parse(self.file_name).getroot()).write(file_name); return True
        except Exception: return False
    def process_xml_data(self, file_name): return self.write_xml(file_name)
    def find_element(self, element_name):
        if self.root is None: self.read_xml()
        return [e for e in self.root.iter() if e.tag==element_name]
