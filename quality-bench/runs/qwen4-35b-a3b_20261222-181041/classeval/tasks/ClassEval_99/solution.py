import zipfile
import os


class ZipFileProcessor:

    def __init__(self, file_name):
        self.file_name = file_name

    def read_zip_file(self):
        """
        Return the list of file names inside the zip archive.
        """
        with zipfile.ZipFile(self.file_name, 'r') as zip_ref:
            return zip_ref.namelist()

    def extract_all(self, output_path):
        """
        Extract all files of the archive into output_path.
        """
        with zipfile.ZipFile(self.file_name, 'r') as zip_ref:
            zip_ref.extractall(output_path)

    def extract_file(self, file_name, output_path):
        """
        Extract a single file from the archive into output_path.
        """
        with zipfile.ZipFile(self.file_name, 'r') as zip_ref:
            zip_ref.extract(file_name, output_path)

    def create_zip_file(self, files, output_file_name):
        """
        Create a zip archive containing the given files.
        """
        with zipfile.ZipFile(output_file_name, 'w') as zip_ref:
            for file in files:
                zip_ref.write(file)