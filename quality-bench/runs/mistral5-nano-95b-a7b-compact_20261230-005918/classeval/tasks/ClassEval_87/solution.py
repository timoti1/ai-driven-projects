import datetime


class TimeUtils:
    """Date/time formatting and arithmetic helpers."""

    def __init__(self):
        self.datetime = datetime.datetime.now()

    def get_current_time(self):
        return self.datetime.strftime("%H:%M:%S")

    def get_current_date(self):
        return self.datetime.strftime("%Y-%m-%d")

    def add_seconds(self, seconds):
        self.datetime += datetime.timedelta(seconds=seconds)
        return self.datetime

    def string_to_datetime(self, string):
        for format_string in ("%Y-%m-%d %H:%M:%S", "%Y-%m-%d", "%H:%M:%S", "%H:%M"):
            try:
                return datetime.datetime.strptime(string, format_string)
            except ValueError:
                pass
        raise ValueError("Unsupported datetime string")

    def datetime_to_string(self, datetime):
        return datetime.strftime("%Y-%m-%d %H:%M:%S")

    def get_minutes(self, string_time1, string_time2):
        first = self.string_to_datetime(string_time1)
        second = self.string_to_datetime(string_time2)
        return (second - first).total_seconds() / 60

    def get_format_time(self, year, month, day, hour, minute, second):
        value = datetime.datetime(year, month, day, hour, minute, second)
        return value.strftime("%Y-%m-%d %H:%M:%S")
