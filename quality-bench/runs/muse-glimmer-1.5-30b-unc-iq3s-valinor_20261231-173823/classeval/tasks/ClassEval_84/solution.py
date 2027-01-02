import json
class TextFileProcessor:
    def __init__(self, file_path): self.file_path=file_path
    def read_file_as_json(self):
        with open(self.file_path) as f: return json.load(f)
    def read_file(self):
        with open(self.file_path) as f: return f.read()
    def write_file(self, content):
        with open(self.file_path,'w') as f: f.write(content if isinstance(content,str) else str(content))
    def process_file(self):
        content=''.join(ch for ch in self.read_file() if ch.isalpha())
        self.write_file(content); return content
