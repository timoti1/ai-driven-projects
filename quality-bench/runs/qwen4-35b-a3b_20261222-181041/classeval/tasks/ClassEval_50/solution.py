import json
import os


class JSONProcessor:
    """
    This is a class to process JSON file, including reading and writing JSON files, as well as processing JSON data by removing a specified key from the JSON object.
    """

    def read_json(self, file_path):
        """
        Read a JSON file and return the data.
        Returns -1 on error, 0 if the file does not exist.
        """
        if not os.path.exists(file_path):
            return 0
        try:
            with open(file_path, 'r') as f:
                return json.load(f)
        except (OSError, IOError, json.JSONDecodeError):
            return -1

    def write_json(self, data, file_path):
        """
        Write data to a JSON file. Returns 1 on success, -1 on error.
        """
        try:
            with open(file_path, 'w') as f:
                json.dump(data, f)
            return 1
        except (OSError, IOError, TypeError):
            return -1

    def process_json(self, file_path, remove_key):
        """
        Read a JSON file, remove the specified key, and write the data back.
        Returns 1 on success, 0 if the file or key does not exist.
        """
        data = self.read_json(file_path)
        if data == 0 or data == -1 or not isinstance(data, dict):
            return 0
        if remove_key not in data:
            return 0
        del data[remove_key]
        return self.write_json(data, file_path)