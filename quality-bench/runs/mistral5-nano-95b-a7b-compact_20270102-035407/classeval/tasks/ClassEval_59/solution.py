from datetime import datetime
import numpy as np


class MovieBookingSystem:
    def __init__(self):
        self.movies = []

    @staticmethod
    def _parse_time(value):
        if isinstance(value, datetime):
            return value
        return datetime.strptime(value, '%H:%M')

    def add_movie(self, name, price, start_time, end_time, n):
        self.movies.append({
            'name': name,
            'price': price,
            'start_time': self._parse_time(start_time),
            'end_time': self._parse_time(end_time),
            'seats': np.zeros((n, n)),
        })

    def book_ticket(self, name, seats_to_book):
        movie = next((movie for movie in self.movies if movie['name'] == name), None)
        if movie is None:
            return 'Movie not found.'
        seats = movie['seats']
        for row, col in seats_to_book:
            if not (0 <= row < seats.shape[0] and 0 <= col < seats.shape[1]) or seats[row, col] != 0:
                return 'Booking failed.'
        for row, col in seats_to_book:
            seats[row, col] = 1
        return 'Booking success.'

    def available_movies(self, start_time, end_time):
        start = self._parse_time(start_time)
        end = self._parse_time(end_time)
        return [
            movie['name'] for movie in self.movies
            if movie['start_time'] >= start and movie['end_time'] <= end
        ]
