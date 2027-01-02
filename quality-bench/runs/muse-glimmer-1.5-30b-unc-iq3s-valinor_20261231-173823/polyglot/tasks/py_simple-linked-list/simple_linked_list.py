class EmptyListException(Exception): pass
class Node:
    def __init__(self,value,next_=None):
        self._value=value; self._next=next_
    def value(self): return self._value
    def next(self): return self._next
class LinkedList:
    def __init__(self,values=None):
        self._head=None
        if values:
            for v in reversed(values): self.push(v)
    def __iter__(self):
        cur=self._head
        while cur: yield cur._value; cur=cur._next
    def __len__(self):
        n=0; cur=self._head
        while cur: n+=1; cur=cur._next
        return n
    def head(self):
        if not self._head: raise EmptyListException("empty")
        return self._head
    def push(self,value): self._head=Node(value,self._head)
    def pop(self):
        if not self._head: raise EmptyListException("empty")
        v=self._head._value; self._head=self._head._next; return v
    def reversed(self):
        return LinkedList(list(reversed(list(self))))
