from datetime import datetime
import numpy as np


class MovieBookingSystem:
    """Movie showtimes and seat booking."""

    def __init__(self):
        self.movies = []

    @staticmethod
    def _time(value):
        if isinstance(value, datetime):
            return value
        hour, minute = map(int, str(value).split(":"))
        return datetime(1900, 1, 1, hour, minute)

    def add_movie(self, name, price, start_time, end_time, n):
        self.movies.append({
            "name": name,
            "price": price,
            "start_time": self._time(start_time),
            "end_time": self._time(end_time),
            "seats": np.zeros((n, n), dtype=float),
        })

    def book_ticket(self, name, seats_to_book):
        movie = next((movie for movie in self.movies if movie["name"] == name), None)
        if movie is None:
            return "Movie not found."
        seats = movie["seats"]
        if any(seats[row, col] != 0 for row, col in seats_to_book):
            return "Booking failed."
        for row, col in seats_to_book:
            if not (0 <= row < seats.shape[0] and 0 <= col < seats.shape[1]):
                return "Booking failed."
            seats[row, col] = 1
        return "Booking success."

    def available_movies(self, start_time, end_time):
        start = self._time(start_time)
        end = self._time(end_time)
        return [
            movie["name"] for movie in self.movies
            if movie["start_time"] >= start and movie["end_time"] <= end
        ]
