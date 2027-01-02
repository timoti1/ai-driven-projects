class Hotel:
    def __init__(self, name, rooms): self.name=name; self.available_rooms=rooms; self.booked_rooms={}
    def book_room(self, room_type, room_number, name):
        if room_number in self.booked_rooms: return False
        self.booked_rooms[room_number]=name; return True
    def check_in(self, room_type, room_number, name):
        return self.book_room(room_type, room_number, name)
    def check_out(self, room_type, room_number):
        if room_number in self.booked_rooms: del self.booked_rooms[room_number]; return True
        return False
    def get_available_rooms(self, room_type):
        # available_rooms may be dict type->list
        if isinstance(self.available_rooms, dict): return [r for r in self.available_rooms.get(room_type,[]) if r not in self.booked_rooms]
        return self.available_rooms
