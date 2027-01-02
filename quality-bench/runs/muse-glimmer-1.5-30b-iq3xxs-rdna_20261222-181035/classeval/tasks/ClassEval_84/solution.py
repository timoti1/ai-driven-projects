
import json
class TextFileProcessor:
    def __init__(self, file_path): self.file_path=file_path
    def read_file_as_json(self):
        with open(self.file_path) as f: return json.load(f)
    def read_file(self):
        with open(self.file_path) as f: return f.read()
    def write_file(self, content):
        with open(self.file_path,'w') as f: f.write(content if isinstance(content,str) else json.dumps(content))
    def process_file(self):
        content=self.read_file()
        filtered=''.join(c for c in content if c.isalpha())
        self.write_file(filtered); return filtered
