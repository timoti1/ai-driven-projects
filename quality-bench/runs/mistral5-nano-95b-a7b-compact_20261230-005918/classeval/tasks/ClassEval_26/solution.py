import csv
import os


class CSVProcessor:
    """Read, write, and truncate a CSV data set."""

    def __init__(self):
        pass

    def read_csv(self, file_name):
        with open(file_name, "r", encoding="utf-8", newline="") as file:
            return list(csv.DictReader(file))

    def write_csv(self, data, file_name):
        if not data:
            with open(file_name, "w", encoding="utf-8", newline=""):
                pass
            return True
        fieldnames = list(data[0].keys()) if isinstance(data[0], dict) else None
        try:
            with open(file_name, "w", encoding="utf-8", newline="") as file:
                if fieldnames is not None:
                    writer = csv.DictWriter(file, fieldnames=fieldnames)
                    writer.writeheader()
                    writer.writerows(data)
                else:
                    writer = csv.writer(file)
                    writer.writerows(data)
            return True
        except (OSError, csv.Error, TypeError, ValueError):
            return False

    def process_csv_data(self, N, save_file_name):
        rows = self.read_csv("data.csv")
        return self.write_csv(rows[:N], save_file_name)
