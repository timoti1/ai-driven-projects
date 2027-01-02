class Hotel:

    def __init__(self, name, rooms):
        self.name = name
        self.available_rooms = rooms
        self.booked_rooms = {}

    def book_room(self, room_type, room_number, name):
        """
        Book a room of the given type for the guest.
        """
        if room_number in self.booked_rooms:
            return False
        if isinstance(self.available_rooms, dict):
            if self.available_rooms.get(room_type, 0) <= 0:
                return False
            self.available_rooms[room_type] -= 1
        else:
            if self.available_rooms <= 0:
                return False
            self.available_rooms -= 1
        self.booked_rooms[room_number] = {'name': name, 'room_type': room_type}
        return True

    def check_in(self, room_type, room_number, name):
        """
        Check a guest into a booked room.
        """
        room = self.booked_rooms.get(room_number)
        if room is None:
            return False
        room['checked_in'] = True
        return True

    def check_out(self, room_type, room_number):
        """
        Check a guest out of a room and free it.
        """
        if room_number not in self.booked_rooms:
            return False
        del self.booked_rooms[room_number]
        if isinstance(self.available_rooms, dict):
            self.available_rooms[room_type] = self.available_rooms.get(room_type, 0) + 1
        else:
            self.available_rooms += 1
        return True

    def get_available_rooms(self, room_type):
        """
        Return the number of available rooms of the given type.
        """
        if isinstance(self.available_rooms, dict):
            return self.available_rooms.get(room_type, 0)
        return self.available_rooms