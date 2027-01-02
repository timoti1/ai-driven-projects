class EmptyListException(Exception):
    def __init__(self, message):
        self.message = message
        super().__init__(message)


class Node:
    def __init__(self, value):
        self._value = value
        self._next = None

    def value(self):
        return self._value

    def next(self):
        return self._next


class LinkedList:
    def __init__(self, values=None):
        self._head = None
        tail = None
        for v in (values or []):
            node = Node(v)
            if tail is None:
                self._head = node
            else:
                tail._next = node
            tail = node

    def __iter__(self):
        node = self._head
        while node is not None:
            yield node.value()
            node = node._next

    def __len__(self):
        n = 0
        node = self._head
        while node is not None:
            n += 1
            node = node._next
        return n

    def head(self):
        if self._head is None:
            raise EmptyListException("empty list")
        return self._head.value()

    def push(self, value):
        node = Node(value)
        node._next = self._head
        self._head = node

    def pop(self):
        if self._head is None:
            raise EmptyListException("empty list")
        value = self._head.value()
        self._head = self._head._next
        return value

    def reversed(self):
        out = LinkedList()
        for v in self:
            out.push(v)
        return out