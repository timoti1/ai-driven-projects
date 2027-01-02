import json
import os


class JSONProcessor:
    """JSON file input/output and top-level key removal."""

    def read_json(self, file_path):
        if not os.path.exists(file_path):
            return 0
        try:
            with open(file_path, "r", encoding="utf-8") as file:
                return json.load(file)
        except (OSError, ValueError, TypeError):
            return -1

    def write_json(self, data, file_path):
        try:
            with open(file_path, "w", encoding="utf-8") as file:
                json.dump(data, file)
            return 1
        except (OSError, ValueError, TypeError):
            return -1

    def process_json(self, file_path, remove_key):
        if not os.path.exists(file_path):
            return 0
        try:
            with open(file_path, "r", encoding="utf-8") as file:
                data = json.load(file)
        except (OSError, ValueError, TypeError):
            return 0
        if not isinstance(data, dict) or remove_key not in data:
            return 0
        del data[remove_key]
        try:
            with open(file_path, "w", encoding="utf-8") as file:
                json.dump(data, file)
            return 1
        except (OSError, ValueError, TypeError):
            return -1
