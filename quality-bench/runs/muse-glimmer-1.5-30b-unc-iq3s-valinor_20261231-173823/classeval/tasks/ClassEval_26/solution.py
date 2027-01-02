import csv
class CSVProcessor:
    def __init__(self): pass
    def read_csv(self, file_name):
        with open(file_name, newline='') as f: return list(csv.reader(f))
    def write_csv(self, data, file_name):
        with open(file_name,'w',newline='') as f: csv.writer(f).writerows(data)
    def process_csv_data(self, N, save_file_name):
        # guess: read? store? Use attribute? try read from last? Common: process first N? Save?
        data=getattr(self,'data',None)
        if data is None:
            # try common files?
            return None
        self.write_csv(data[:N], save_file_name)
