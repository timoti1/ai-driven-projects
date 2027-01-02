class VendingMachine:
    """Inventory, coin balance, purchases, and restocking."""

    def __init__(self):
        self.inventory = {}
        self.balance = 0

    def add_item(self, item_name, price, quantity):
        self.inventory[item_name] = {"price": price, "quantity": quantity}
        return None

    def insert_coin(self, amount):
        self.balance += amount
        return self.balance

    def purchase_item(self, item_name):
        item = self.inventory.get(item_name)
        if item is None or item["quantity"] <= 0 or self.balance < item["price"]:
            return False
        self.balance -= item["price"]
        item["quantity"] -= 1
        return self.balance

    def restock_item(self, item_name, quantity):
        if item_name not in self.inventory:
            return False
        self.inventory[item_name]["quantity"] += quantity
        return True

    def display_items(self):
        if not self.inventory:
            return False
        return ", ".join(
            f"{name} - ${item['price']} [{item['quantity']}]"
            for name, item in self.inventory.items()
        )
