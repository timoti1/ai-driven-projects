class Hotel:
    def __init__(self, name, rooms):
        self.name = name
        self.available_rooms = rooms
        self.booked_rooms = {}

    def book_room(self, room_type, room_number, name):
        key = (room_type, room_number)
        if key in self.booked_rooms:
            return False
        if isinstance(self.available_rooms, dict):
            if room_number not in self.available_rooms.get(room_type, []):
                return False
            self.available_rooms[room_type].remove(room_number)
        elif isinstance(self.available_rooms, int):
            if self.available_rooms <= 0:
                return False
            self.available_rooms -= 1
        else:
            return False
        self.booked_rooms[key] = {'name': name, 'status': 'booked'}
        return True

    def check_in(self, room_type, room_number, name):
        if not self.book_room(room_type, room_number, name):
            return False
        self.booked_rooms[(room_type, room_number)]['status'] = 'checked_in'
        return True

    def check_out(self, room_type, room_number):
        key = (room_type, room_number)
        if key not in self.booked_rooms:
            return False
        del self.booked_rooms[key]
        if isinstance(self.available_rooms, dict):
            self.available_rooms.setdefault(room_type, []).append(room_number)
        elif isinstance(self.available_rooms, int):
            self.available_rooms += 1
        return True

    def get_available_rooms(self, room_type):
        if isinstance(self.available_rooms, dict):
            return self.available_rooms.get(room_type, [])
        if isinstance(self.available_rooms, int):
            return self.available_rooms
        return []
