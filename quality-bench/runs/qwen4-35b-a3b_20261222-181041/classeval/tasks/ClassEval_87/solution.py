import datetime
import time


class TimeUtils:

    def __init__(self):
        self.datetime = datetime.datetime.now()

    def get_current_time(self):
        """Return the current time as a HH:MM:SS string."""
        return self.datetime.strftime('%H:%M:%S')

    def get_current_date(self):
        """Return the current date as a YYYY-MM-DD string."""
        return self.datetime.strftime('%Y-%m-%d')

    def add_seconds(self, seconds):
        """Add the given number of seconds and return the new datetime."""
        self.datetime = self.datetime + datetime.timedelta(seconds=seconds)
        return self.datetime

    def string_to_datetime(self, string):
        """Parse a string into a datetime object."""
        for fmt in ('%Y-%m-%d %H:%M:%S', '%Y-%m-%d %H:%M', '%H:%M:%S', '%H:%M'):
            try:
                return datetime.datetime.strptime(string, fmt)
            except ValueError:
                continue
        return None

    def datetime_to_string(self, datetime_obj):
        """Format a datetime object as a string."""
        return datetime_obj.strftime('%Y-%m-%d %H:%M:%S')

    def get_minutes(self, string_time1, string_time2):
        """Return the number of minutes between two time strings."""
        d1 = self.string_to_datetime(string_time1)
        d2 = self.string_to_datetime(string_time2)
        if d1 is None or d2 is None:
            return None
        return int(abs((d2 - d1).total_seconds()) // 60)

    def get_format_time(self, year, month, day, hour, minute, second):
        """Build a datetime from the given components."""
        return datetime.datetime(year, month, day, hour, minute, second)