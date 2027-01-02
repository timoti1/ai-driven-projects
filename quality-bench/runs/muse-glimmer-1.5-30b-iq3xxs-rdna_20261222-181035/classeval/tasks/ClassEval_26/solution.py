
import csv
class CSVProcessor:
    def __init__(self): pass
    def read_csv(self, file_name):
        with open(file_name) as f: return list(csv.reader(f))
    def write_csv(self, data, file_name):
        with open(file_name,'w',newline='') as f: csv.writer(f).writerows(data)
    def process_csv_data(self, N, save_file_name):
        # guess: process? Maybe read? Without input file ambiguous. Return None / try reading N?
        return None
