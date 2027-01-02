import csv
import os


class CSVProcessor:
    """Reads, writes and slices CSV files."""

    def __init__(self):
        self.data = None

    def read_csv(self, file_name):
        """Read a csv file and return its rows as a list of lists."""
        data = []
        try:
            with open(file_name, mode='r', newline='', encoding='utf-8') as f:
                sample = f.read(4096)
                f.seek(0)
                try:
                    dialect = csv.Sniffer().sniff(sample) if sample else csv.excel
                except csv.Error:
                    dialect = csv.excel
                reader = csv.reader(f, dialect)
                for row in reader:
                    data.append(row)
        except OSError:
            return None
        self.data = data
        return data

    def write_csv(self, data, file_name):
        """Write rows (list of lists) to a csv file."""
        if data is None:
            data = []
        if not isinstance(data, (list, tuple)):
            data = list(data)
        with open(file_name, mode='w', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            for row in data:
                if isinstance(row, dict):
                    writer.writerow(list(row.keys()) if not hasattr(row, '__iter__') or isinstance(row, str) else list(row.values()))
                else:
                    writer.writerow(row)
        self.data = [list(r) if isinstance(r, (list, tuple)) else [r] for r in data]
        return None

    def process_csv_data(self, N, save_file_name):
        """Keep the first N rows (after the header) of the loaded data and save them."""
        data = self.data if self.data else []
        N = int(N) if N is not None else len(data)
        if N < 0:
            N = 0
        result = data[:N]
        self.write_csv(result, save_file_name)
        return result
