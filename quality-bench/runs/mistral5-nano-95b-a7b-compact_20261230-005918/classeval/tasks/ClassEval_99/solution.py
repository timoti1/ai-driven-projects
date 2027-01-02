import os
import zipfile


class ZipFileProcessor:
    """Read, extract, and create ZIP archives."""

    def __init__(self, file_name):
        self.file_name = file_name

    def read_zip_file(self):
        with zipfile.ZipFile(self.file_name, "r") as archive:
            return archive.namelist()

    def extract_all(self, output_path):
        with zipfile.ZipFile(self.file_name, "r") as archive:
            archive.extractall(output_path)
        return None

    def extract_file(self, file_name, output_path):
        with zipfile.ZipFile(self.file_name, "r") as archive:
            return archive.extract(file_name, output_path)

    def create_zip_file(self, files, output_file_name):
        with zipfile.ZipFile(output_file_name, "w") as archive:
            for file_name in files:
                archive.write(file_name, os.path.basename(file_name))
        return None
