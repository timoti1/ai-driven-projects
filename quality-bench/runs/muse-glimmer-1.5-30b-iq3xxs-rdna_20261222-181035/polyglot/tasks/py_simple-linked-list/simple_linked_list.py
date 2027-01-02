
class EmptyListException(Exception): pass
class Node:
    def __init__(self, value, next_node=None):
        self._value=value; self._next=next_node
    def value(self): return self._value
    def next(self): return self._next
class LinkedList:
    def __init__(self, values=None):
        self._head=None
        if values:
            for v in reversed(values): self.push(v)
    def __iter__(self):
        cur=self._head
        while cur: yield cur.value(); cur=cur.next()
    def __len__(self): return sum(1 for _ in self)
    def head(self):
        if self._head is None: raise EmptyListException("List is empty")
        return self._head
    def push(self, value): self._head=Node(value, self._head)
    def pop(self):
        if self._head is None: raise EmptyListException("List is empty")
        v=self._head.value(); self._head=self._head.next(); return v
    def reversed(self):
        return list(reversed(list(self)))
