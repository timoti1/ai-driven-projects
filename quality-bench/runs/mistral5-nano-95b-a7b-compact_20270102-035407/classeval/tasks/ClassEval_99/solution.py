import zipfile
import os


class ZipFileProcessor:
    def __init__(self, file_name):
        self.file_name = file_name

    def read_zip_file(self):
        with zipfile.ZipFile(self.file_name, 'r') as archive:
            return archive.namelist()

    def extract_all(self, output_path):
        with zipfile.ZipFile(self.file_name, 'r') as archive:
            archive.extractall(output_path)

    def extract_file(self, file_name, output_path):
        with zipfile.ZipFile(self.file_name, 'r') as archive:
            return archive.extract(file_name, output_path)

    def create_zip_file(self, files, output_file_name):
        with zipfile.ZipFile(output_file_name, 'w', zipfile.ZIP_DEFLATED) as archive:
            for file_name in files:
                archive.write(file_name, os.path.basename(file_name))
        return True
