class ShoppingCart:
    """
    The class manages items, their prices, quantities, and allows to for add, removie, view items, and calculate the total price.
    """

    def __init__(self):
        """
        Initialize the items representing the shopping list as an empty dictionary.
        """
        self.items = {}

    def add_item(self, item, price, quantity=1):
        """
        Add item information to the shopping list items.
        """
        self.items[item] = {"price": price, "quantity": quantity}

    def remove_item(self, item, quantity=1):
        """
        Subtract the specified quantity of an item from the shopping list.
        """
        if item not in self.items:
            return
        self.items[item]['quantity'] -= quantity
        if self.items[item]['quantity'] <= 0:
            del self.items[item]

    def view_items(self) -> dict:
        """
        Return the current shopping list items.
        """
        return self.items

    def total_price(self) -> float:
        """
        Calculate the total price of all items in the shopping list.
        """
        return float(sum(info['price'] * info['quantity'] for info in self.items.values()))