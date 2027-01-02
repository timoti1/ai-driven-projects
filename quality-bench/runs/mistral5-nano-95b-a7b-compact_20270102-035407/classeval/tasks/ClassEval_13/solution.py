class BookManagement:
    def __init__(self):
        self.inventory = {}

    def _sort_inventory(self):
        self.inventory = dict(sorted(self.inventory.items()))

    def add_book(self, title, quantity=1):
        if quantity <= 0:
            return False
        self.inventory[title] = self.inventory.get(title, 0) + quantity
        self._sort_inventory()
        return True

    def remove_book(self, title, quantity):
        if quantity <= 0 or title not in self.inventory or quantity > self.inventory[title]:
            return False
        if quantity == self.inventory[title]:
            del self.inventory[title]
        else:
            self.inventory[title] -= quantity
        return True

    def view_inventory(self):
        return self.inventory

    def view_book_quantity(self, title):
        return self.inventory.get(title, 0)
