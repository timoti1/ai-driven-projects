class EmptyListException(Exception):
    def __init__(self, message="The list is empty."):
        super().__init__(message)
        self.message = message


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
        self._tail = None
        self._len = 0
        if values is not None:
            for value in values:
                node = Node(value)
                if self._head is None:
                    self._head = self._tail = node
                else:
                    self._tail._next = node
                    self._tail = node
                self._len += 1

    def __iter__(self):
        current = self._head
        while current is not None:
            yield current.value()
            current = current.next()

    def __len__(self):
        return self._len

    def head(self):
        if self._head is None:
            raise EmptyListException("The list is empty.")
        return self._head

    def push(self, value):
        node = Node(value)
        node._next = self._head
        self._head = node
        if self._tail is None:
            self._tail = node
        self._len += 1

    def pop(self):
        if self._head is None:
            raise EmptyListException("The list is empty.")
        value = self._head.value()
        self._head = self._head.next()
        self._len -= 1
        if self._head is None:
            self._tail = None
        return value

    def reversed(self):
        values = list(self)
        for value in reversed(values):
            yield value
