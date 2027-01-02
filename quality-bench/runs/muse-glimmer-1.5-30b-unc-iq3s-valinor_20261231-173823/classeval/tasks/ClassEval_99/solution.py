import zipfile
class ZipFileProcessor:
    def __init__(self, file_name): self.file_name=file_name
    def read_zip_file(self):
        with zipfile.ZipFile(self.file_name) as z: return z.namelist()
    def extract_all(self, output_path):
        with zipfile.ZipFile(self.file_name) as z: z.extractall(output_path)
    def extract_file(self, file_name, output_path):
        with zipfile.ZipFile(self.file_name) as z: z.extract(file_name, output_path)
    def create_zip_file(self, files, output_file_name):
        with zipfile.ZipFile(output_file_name,'w') as z:
            for f in files: z.write(f)
