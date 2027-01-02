class BookManagement:
    """
    This is a class as managing books system, which supports to add and remove books from the inventory dict, view the inventory, and check the quantity of a specific book.
    """

    def __init__(self):
        """
        Initialize the inventory of Book Manager.
        """
        self.inventory = {}

    def add_book(self, title, quantity=1):
        """
        Add one or several books to inventory which is sorted by book title.
        """
        if title in self.inventory:
            self.inventory[title] += quantity
        else:
            self.inventory[title] = quantity
        self.inventory = dict(sorted(self.inventory.items()))

    def remove_book(self, title, quantity):
        """
        Remove one or several books from inventory which is sorted by book title.
        Return False while getting invalid input.
        """
        if title not in self.inventory or quantity <= 0 or self.inventory[title] < quantity:
            return False
        self.inventory[title] -= quantity
        if self.inventory[title] == 0:
            del self.inventory[title]
        self.inventory = dict(sorted(self.inventory.items()))
        return True

    def view_inventory(self):
        """
        Get the inventory of the Book Management.
        """
        return self.inventory

    def view_book_quantity(self, title):
        """
        Get the quantity of a book. Return 0 when the title does not exist in self.inventory.
        """
        return self.inventory.get(title, 0)