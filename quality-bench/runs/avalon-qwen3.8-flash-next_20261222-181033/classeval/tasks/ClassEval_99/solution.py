import os
import zipfile


class ZipFileProcessor:
    """A small helper around zip archives."""

    def __init__(self, file_name):
        self.file_name = file_name

    def read_zip_file(self):
        """Return the list of file names stored inside the zip file."""
        try:
            with zipfile.ZipFile(self.file_name, 'r') as archive:
                return archive.namelist()
        except (zipfile.BadZipFile, OSError):
            return []

    def extract_all(self, output_path):
        """Extract every file of the zip file into the given directory."""
        try:
            with zipfile.ZipFile(self.file_name, 'r') as archive:
                archive.extractall(output_path)
        except (zipfile.BadZipFile, OSError):
            return False
        return True

    def extract_file(self, file_name, output_path):
        """Extract a single file of the zip file into the given directory."""
        try:
            with zipfile.ZipFile(self.file_name, 'r') as archive:
                if file_name not in archive.namelist():
                    return False
                archive.extract(file_name, output_path)
        except (zipfile.BadZipFile, OSError):
            return False
        return True

    def create_zip_file(self, files, output_file_name):
        """Create a zip archive holding the given list of files."""
        target = output_file_name if output_file_name is not None else self.file_name
        try:
            with zipfile.ZipFile(target, 'w', zipfile.ZIP_DEFLATED) as archive:
                for file_name in files:
                    if os.path.isdir(file_name):
                        for root, _dirs, names in os.walk(file_name):
                            for name in names:
                                full = os.path.join(root, name)
                                archive.write(
                                    full, os.path.relpath(full, os.path.dirname(file_name))
                                )
                    else:
                        archive.write(file_name, os.path.basename(file_name))
        except OSError:
            return False
        return True
