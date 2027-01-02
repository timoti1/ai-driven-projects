import csv


class CSVProcessor:

    def __init__(self):
        self.data = []

    def read_csv(self, file_name):
        """Read a CSV file and return its rows as a list of lists."""
        with open(file_name, 'r', newline='') as f:
            self.data = [row for row in csv.reader(f)]
        return self.data

    def write_csv(self, data, file_name):
        """Write the given rows (list of lists) to a CSV file."""
        with open(file_name, 'w', newline='') as f:
            writer = csv.writer(f)
            for row in data:
                writer.writerow(row)

    def process_csv_data(self, N, save_file_name):
        """Keep the first N rows of the loaded data and save them to save_file_name."""
        rows = self.data[:N]
        self.write_csv(rows, save_file_name)
        return rows