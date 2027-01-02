
from datetime import datetime
import numpy as np
class MovieBookingSystem:
    def __init__(self): self.movies=[]
    def add_movie(self, name, price, start_time, end_time, n):
        def parse(t):
            h,m=map(int,t.split(':')); return datetime(1900,1,1,h,m)
        self.movies.append({'name':name,'price':price,'start_time':parse(start_time),'end_time':parse(end_time),'seats':np.zeros((n,n))})
    def book_ticket(self, name, seats_to_book):
        for m in self.movies:
            if m['name']==name:
                for r,c in seats_to_book:
                    if m['seats'][r][c]!=0: return 'Booking failed.'
                for r,c in seats_to_book: m['seats'][r][c]=1
                return 'Booking success.'
        return 'Movie not found.'
    def available_movies(self, start_time, end_time):
        def parse(t):
            h,m=map(int,t.split(':')); return datetime(1900,1,1,h,m)
        s,e=parse(start_time),parse(end_time)
        return [m['name'] for m in self.movies if m['start_time']>=s and m['end_time']<=e]
