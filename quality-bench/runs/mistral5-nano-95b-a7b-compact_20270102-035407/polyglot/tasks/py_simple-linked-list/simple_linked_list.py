class EmptyListException(Exception):
    pass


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
                self._append(value)

    def _append(self, value):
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
        result = LinkedList()
        for value in self:
            result.push(value)
        return result
