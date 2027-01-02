
import json, os
class JSONProcessor:
    def read_json(self, file_path):
        if not os.path.exists(file_path): return 0
        try:
            with open(file_path) as f: return json.load(f)
        except Exception: return -1
    def write_json(self, data, file_path):
        try:
            with open(file_path,'w') as f: json.dump(data,f)
            return 1
        except Exception: return -1
    def process_json(self, file_path, remove_key):
        if not os.path.exists(file_path): return 0
        try:
            with open(file_path) as f: data=json.load(f)
        except Exception: return 0
        if remove_key not in data: return 0
        del data[remove_key]
        try:
            with open(file_path,'w') as f: json.dump(data,f)
            return 1
        except Exception: return 0
