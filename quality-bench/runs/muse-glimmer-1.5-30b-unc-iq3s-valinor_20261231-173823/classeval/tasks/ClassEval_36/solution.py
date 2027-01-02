from datetime import datetime
class EmailClient:
    def __init__(self, addr, capacity): self.addr=addr; self.capacity=capacity; self.inbox=[]
    def send_to(self, recv, content, size):
        if not recv.is_full_with_one_more_email(size):
            email={'sender':self.addr,'receiver':recv.addr,'content':content,'size':size,'time':datetime.now().strftime('%Y-%m-%d %H:%M:%S'),'state':'unread'}
            recv.inbox.append(email); return True
        return False
    def fetch(self):
        for e in self.inbox:
            if e.get('state')=='unread': e['state']='read'; return e
        return None
    def is_full_with_one_more_email(self, size): return self.get_occupied_size()+size>self.capacity
    def get_occupied_size(self): return sum(e.get('size',0) for e in self.inbox)
    def clear_inbox(self, size):
        while self.inbox and self.get_occupied_size()+size>self.capacity:
            self.inbox.pop(0)
