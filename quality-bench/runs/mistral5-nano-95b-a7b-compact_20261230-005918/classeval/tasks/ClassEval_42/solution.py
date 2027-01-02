class Hotel:
    """Track room bookings and check-in state."""

    def __init__(self, name, rooms):
        self.name = name
        self.available_rooms = rooms
        self.booked_rooms = {}

    def _count(self, room_type=None):
        if isinstance(self.available_rooms, dict):
            return self.available_rooms.get(room_type, 0)
        return self.available_rooms

    def book_room(self, room_type, room_number, name):
        count = self._count(room_type)
        if count <= 0 or room_number in self.booked_rooms:
            return False
        if isinstance(self.available_rooms, dict):
            self.available_rooms[room_type] = count - 1
        else:
            self.available_rooms = count - 1
        self.booked_rooms[room_number] = {
            "room_type": room_type, "name": name, "checked_in": False,
        }
        return True

    def check_in(self, room_type, room_number, name):
        booking = self.booked_rooms.get(room_number)
        if booking is None:
            return self.book_room(room_type, room_number, name)
        booking["checked_in"] = True
        booking["name"] = name
        return True

    def check_out(self, room_type, room_number):
        if room_number not in self.booked_rooms:
            return False
        del self.booked_rooms[room_number]
        if isinstance(self.available_rooms, dict):
            self.available_rooms[room_type] = self.available_rooms.get(room_type, 0) + 1
        else:
            self.available_rooms += 1
        return True

    def get_available_rooms(self, room_type):
        return self._count(room_type)
