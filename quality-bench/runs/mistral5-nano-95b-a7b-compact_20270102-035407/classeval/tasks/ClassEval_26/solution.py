import csv


class CSVProcessor:
    def __init__(self):
        self.data = []

    def read_csv(self, file_name):
        with open(file_name, 'r', newline='', encoding='utf-8') as file:
            self.data = list(csv.DictReader(file))
        return self.data

    def write_csv(self, data, file_name):
        if not data:
            with open(file_name, 'w', newline='', encoding='utf-8'):
                pass
            return
        with open(file_name, 'w', newline='', encoding='utf-8') as file:
            writer = csv.DictWriter(file, fieldnames=list(data[0]))
            writer.writeheader()
            writer.writerows(data)

    def process_csv_data(self, N, save_file_name):
        if not self.data:
            try:
                self.read_csv('data.csv')
            except FileNotFoundError:
                self.read_csv('input.csv')
        self.write_csv(self.data[:N], save_file_name)
        return self.data[:N]
