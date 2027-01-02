import json
import os


class JSONProcessor:
    def read_json(self, file_path):
        if not os.path.exists(file_path):
            return 0
        try:
            with open(file_path, 'r', encoding='utf-8') as file:
                return json.load(file)
        except (OSError, json.JSONDecodeError):
            return -1

    def write_json(self, data, file_path):
        try:
            with open(file_path, 'w', encoding='utf-8') as file:
                json.dump(data, file)
            return 1
        except (OSError, TypeError):
            return -1

    def process_json(self, file_path, remove_key):
        data = self.read_json(file_path)
        if data == 0 or data == -1 or not isinstance(data, dict) or remove_key not in data:
            return 0
        del data[remove_key]
        return 1 if self.write_json(data, file_path) == 1 else 0
