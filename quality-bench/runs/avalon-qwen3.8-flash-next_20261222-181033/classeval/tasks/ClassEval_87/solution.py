import datetime
import time


class TimeUtils:
    """A collection of small date and time helpers."""

    FORMAT = '%Y-%m-%d %H:%M:%S'

    def __init__(self):
        self.datetime = datetime.datetime.now()

    @staticmethod
    def _parse(string):
        """Parse a date/time string in one of the common formats."""
        if isinstance(string, datetime.datetime):
            return string
        if isinstance(string, datetime.date):
            return datetime.datetime(string.year, string.month, string.day)
        text = str(string).strip()
        try:
            return datetime.datetime.fromisoformat(text.replace('T', ' ').replace('Z', ''))
        except ValueError:
            pass
        for fmt in (
            '%Y-%m-%d %H:%M:%S',
            '%Y-%m-%d %H:%M',
            '%Y-%m-%d',
            '%d-%m-%Y %H:%M:%S',
            '%d-%m-%Y',
            '%H:%M:%S',
            '%H:%M',
            '%Y/%m/%d %H:%M:%S',
            '%Y/%m/%d',
        ):
            try:
                return datetime.datetime.strptime(text, fmt)
            except ValueError:
                continue
        raise ValueError('Unsupported time string: %s' % string)

    def get_current_time(self):
        """Return the current time as a 'HH:MM:SS' string."""
        return datetime.datetime.now().strftime('%H:%M:%S')

    def get_current_date(self):
        """Return the current date as a 'YYYY-MM-DD' string."""
        return datetime.datetime.now().strftime('%Y-%m-%d')

    def add_seconds(self, seconds):
        """Return the stored datetime moved by the given amount of seconds."""
        return self.datetime + datetime.timedelta(seconds=seconds)

    def string_to_datetime(self, string):
        """Convert a date/time string into a datetime object."""
        return self._parse(string)

    def datetime_to_string(self, datetime):
        """Convert a datetime object into a 'YYYY-MM-DD HH:MM:SS' string."""
        value = datetime
        if value.microsecond:
            return value.strftime('%Y-%m-%d %H:%M:%S.%f')
        return value.strftime(self.FORMAT)

    def get_minutes(self, string_time1, string_time2):
        """Return the amount of minutes between two date/time strings."""
        first = self._parse(string_time1)
        second = self._parse(string_time2)
        return int(abs((second - first).total_seconds()) // 60)

    def get_format_time(self, year, month, day, hour, minute, second):
        """Build a formatted 'YYYY-MM-DD HH:MM:SS' string out of its parts."""
        return datetime.datetime(
            int(year), int(month), int(day), int(hour), int(minute), int(second)
        ).strftime(self.FORMAT)
