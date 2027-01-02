from datetime import datetime
import numpy as np


class MovieBookingSystem:
    """
    this is a class as movie booking system, which allows to add movies, book tickets and check the available movies within a given time range.
    """

    def __init__(self):
        """
        Initialize movies containing the information about movies.
        """
        self.movies = []

    @staticmethod
    def _parse_time(time_str):
        hour, minute = time_str.split(':')
        return datetime(1900, 1, 1, int(hour), int(minute))

    def add_movie(self, name, price, start_time, end_time, n):
        """
        Add a new movie into self.movies.
        """
        self.movies.append({
            'name': name,
            'price': price,
            'start_time': self._parse_time(start_time),
            'end_time': self._parse_time(end_time),
            'seats': np.zeros((n, n)),
        })

    def book_ticket(self, name, seats_to_book):
        """
        Book tickets for a movie.
        """
        for movie in self.movies:
            if movie['name'] == name:
                size = movie['seats'].shape[0]
                for row, col in seats_to_book:
                    if not (0 <= row < size and 0 <= col < size):
                        return 'Booking failed.'
                    if movie['seats'][row][col] != 0:
                        return 'Booking failed.'
                for row, col in seats_to_book:
                    movie['seats'][row][col] = 1
                return 'Booking success.'
        return 'Movie not found.'

    def available_movies(self, start_time, end_time):
        """
        Get a list of available movies within the specified time range.
        """
        start = self._parse_time(start_time)
        end = self._parse_time(end_time)
        return [
            movie['name'] for movie in self.movies
            if movie['start_time'] >= start and movie['end_time'] <= end
        ]