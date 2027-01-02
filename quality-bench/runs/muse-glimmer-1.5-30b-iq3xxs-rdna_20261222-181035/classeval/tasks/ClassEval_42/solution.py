
class Hotel:
    def __init__(self, name, rooms):
        self.name=name; self.available_rooms=rooms; self.booked_rooms={}
        # rooms expected dict type->count or list
        if isinstance(rooms, dict): self.available_rooms=dict(rooms)
        else: self.available_rooms={}
    def book_room(self, room_type, room_number, name):
        self.booked_rooms[room_number]={'room_type':room_type,'name':name}; return True
    def check_in(self, room_type, room_number, name):
        if room_type in self.available_rooms and self.available_rooms[room_type]>0:
            self.available_rooms[room_type]-=1; self.booked_rooms[room_number]=name; return True
        return False
    def check_out(self, room_type, room_number):
        if room_number in self.booked_rooms:
            del self.booked_rooms[room_number]
            if room_type in self.available_rooms: self.available_rooms[room_type]+=1
            return True
        return False
    def get_available_rooms(self, room_type): return self.available_rooms.get(room_type,0)
