class ShoppingCart:
    """Items with prices and quantities."""

    def __init__(self):
        self.items = {}

    def add_item(self, item, price, quantity=1):
        if item in self.items:
            self.items[item]["quantity"] += quantity
            self.items[item]["price"] = price
        else:
            self.items[item] = {"price": price, "quantity": quantity}
        return None

    def remove_item(self, item, quantity=1):
        if item not in self.items:
            return None
        remaining = self.items[item]["quantity"] - quantity
        if remaining <= 0:
            del self.items[item]
        else:
            self.items[item]["quantity"] = remaining
        return None

    def view_items(self):
        return self.items

    def total_price(self):
        return sum(item["price"] * item["quantity"] for item in self.items.values())
