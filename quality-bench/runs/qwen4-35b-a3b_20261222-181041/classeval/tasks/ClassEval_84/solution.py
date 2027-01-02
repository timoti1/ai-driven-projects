import json


class TextFileProcessor:
    """
    The class handles reading, writing, and processing text files. It can read the file as JSON, read the raw text, write content to the file, and process the file by removing non-alphabetic characters.
    """

    def __init__(self, file_path):
        """
        Initialize the file path.
        """
        self.file_path = file_path

    def read_file_as_json(self):
        """
        Read the file as JSON format.
        """
        with open(self.file_path, 'r') as f:
            return json.load(f)

    def read_file(self):
        """
        Read and return the content of the file.
        """
        with open(self.file_path, 'r') as f:
            return f.read()

    def write_file(self, content):
        """
        Write content into the file, overwriting if it exists.
        """
        with open(self.file_path, 'w') as f:
            f.write(content if isinstance(content, str) else str(content))

    def process_file(self):
        """
        Read the file, filter out non-alphabetic characters, overwrite the
        processed data into the same file, and return it.
        """
        content = self.read_file()
        processed = ''.join(c for c in content if c.isalpha())
        self.write_file(processed)
        return processed