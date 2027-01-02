import json, os
class JSONProcessor:
    def read_json(self, file_path):
        try:
            with open(file_path) as f: return json.load(f)
        except FileNotFoundError: return 0
        except Exception: return -1
    def write_json(self, data, file_path):
        try:
            with open(file_path,'w') as f: json.dump(data,f)
            return 1
        except Exception: return -1
    def process_json(self, file_path, remove_key):
        data=self.read_json(file_path)
        if data==0 or data==-1 or not isinstance(data,dict) or remove_key not in data: return 0
        del data[remove_key]
        return 1 if self.write_json(data, file_path)==1 else 0
