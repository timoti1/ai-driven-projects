import json


class TextFileProcessor:
    """Read, write, and alphabetic-filter a text file."""

    def __init__(self, file_path):
        self.file_path = file_path

    def read_file_as_json(self):
        with open(self.file_path, "r", encoding="utf-8") as file:
            return json.load(file)

    def read_file(self):
        with open(self.file_path, "r", encoding="utf-8") as file:
            return file.read()

    def write_file(self, content):
        with open(self.file_path, "w", encoding="utf-8") as file:
            if isinstance(content, str):
                file.write(content)
            else:
                json.dump(content, file)
        return None

    def process_file(self):
        content = self.read_file()
        processed = "".join(char for char in content if char.isalpha())
        self.write_file(processed)
        return processed
