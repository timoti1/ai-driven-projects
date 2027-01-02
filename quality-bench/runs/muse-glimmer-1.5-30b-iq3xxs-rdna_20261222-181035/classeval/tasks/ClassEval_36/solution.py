
from datetime import datetime
class EmailClient:
    def __init__(self, addr, capacity): self.addr=addr; self.capacity=capacity; self.inbox=[]
    def send_to(self, recv, content, size):
        if not isinstance(recv, EmailClient) or recv.is_full_with_one_more_email(size): return False
        recv.inbox.append({'sender':self.addr,'receiver':recv.addr,'content':content,'size':size,'time':datetime.now().strftime('%Y-%m-%d %H:%M:%S'),'state':'unread'})
        return True
    def fetch(self):
        for m in self.inbox:
            if m.get('state')=='unread': m['state']='read'; return m
        return None
    def is_full_with_one_more_email(self, size): return self.get_occupied_size()+size>self.capacity
    def get_occupied_size(self): return sum(m.get('size',0) for m in self.inbox if isinstance(m,dict))
    def clear_inbox(self, size):
        while self.inbox and self.get_occupied_size()+size>self.capacity:
            self.inbox.pop(0)
