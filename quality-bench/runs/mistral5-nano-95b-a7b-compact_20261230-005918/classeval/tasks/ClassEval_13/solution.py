class BookManagement:
    """Manage book titles and their quantities in insertion-sorted order."""

    def __init__(self):
        self.inventory = {}

    def _sort_inventory(self):
        self.inventory = dict(sorted(self.inventory.items()))

    def add_book(self, title, quantity=1):
        self.inventory[title] = self.inventory.get(title, 0) + quantity
        self._sort_inventory()
        return True

    def remove_book(self, title, quantity):
        if title not in self.inventory or quantity <= 0 or self.inventory[title] < quantity:
            return False
        remaining = self.inventory[title] - quantity
        if remaining:
            self.inventory[title] = remaining
        else:
            del self.inventory[title]
        self._sort_inventory()
        return True

    def view_inventory(self):
        return self.inventory

    def view_book_quantity(self, title):
        return self.inventory.get(title, 0)
