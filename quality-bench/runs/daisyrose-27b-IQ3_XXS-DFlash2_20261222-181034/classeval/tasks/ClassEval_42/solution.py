class Hotel:

    def __init__(self, name, rooms):
        self.name = name
        self.available_rooms = rooms
        self.booked_rooms = {}

    def book_room(self, room_type, room_number, name):
        pass

    def check_in(self, room_type, room_number, name):
        pass

    def check_out(self, room_type, room_number):
        pass

    def get_available_rooms(self, room_type):
        pass
