class Hotel:
    """A small hotel booking helper."""

    def __init__(self, name, rooms):
        self.name = name
        self.available_rooms = rooms
        self.booked_rooms = {}

    def _rooms_of(self, room_type):
        if isinstance(self.available_rooms, dict):
            if room_type not in self.available_rooms:
                self.available_rooms[room_type] = []
            return self.available_rooms[room_type]
        return self.available_rooms

    def book_room(self, room_type, room_number, name):
        """Book a room for a guest. Returns True when the room could be booked."""
        rooms = self._rooms_of(room_type)
        if room_number not in rooms:
            return False
        rooms.remove(room_number)
        self.booked_rooms[(room_type, room_number)] = {
            'name': name,
            'room_type': room_type,
            'room_number': room_number,
            'status': 'booked',
        }
        return True

    def check_in(self, room_type, room_number, name):
        """Check a guest into a room. Returns True on success."""
        rooms = self._rooms_of(room_type)
        key = (room_type, room_number)
        if room_number in rooms:
            rooms.remove(room_number)
        elif key not in self.booked_rooms:
            return False
        self.booked_rooms[key] = {
            'name': name,
            'room_type': room_type,
            'room_number': room_number,
            'status': 'checked_in',
        }
        return True

    def check_out(self, room_type, room_number):
        """Check a guest out of a room and make it available again. Returns True on success."""
        key = (room_type, room_number)
        if key not in self.booked_rooms:
            return False
        self.booked_rooms.pop(key)
        rooms = self._rooms_of(room_type)
        if room_number not in rooms:
            rooms.append(room_number)
        return True

    def get_available_rooms(self, room_type):
        """Return the list of the still available rooms of the given type."""
        return list(self._rooms_of(room_type))
