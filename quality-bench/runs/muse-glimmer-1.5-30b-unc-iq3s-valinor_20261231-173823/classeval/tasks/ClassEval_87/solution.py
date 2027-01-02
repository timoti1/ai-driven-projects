import datetime, time
class TimeUtils:
    def __init__(self): self.datetime=datetime.datetime.now()
    def get_current_time(self): return datetime.datetime.now()
    def get_current_date(self): return datetime.datetime.now().date()
    def add_seconds(self, seconds): return self.datetime+datetime.timedelta(seconds=seconds)
    def string_to_datetime(self, string):
        for fmt in ('%Y-%m-%d %H:%M:%S','%Y-%m-%d','%H:%M:%S'):
            try: return datetime.datetime.strptime(string, fmt)
            except: pass
        return datetime.datetime.fromisoformat(string)
    def datetime_to_string(self, datetime): return datetime.strftime('%Y-%m-%d %H:%M:%S')
    def get_minutes(self, string_time1, string_time2): return abs((self.string_to_datetime(string_time2)-self.string_to_datetime(string_time1)).total_seconds()/60)
    def get_format_time(self, year, month, day, hour, minute, second): return datetime.datetime(year,month,day,hour,minute,second).strftime('%Y-%m-%d %H:%M:%S')
