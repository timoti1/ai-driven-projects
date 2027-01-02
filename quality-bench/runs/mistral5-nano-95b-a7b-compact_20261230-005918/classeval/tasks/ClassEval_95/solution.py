class Warehouse:
    """Product inventory and order tracking."""

    def __init__(self):
        self.inventory = {}
        self.orders = {}

    def add_product(self, product_id, name, quantity):
        self.inventory[product_id] = {"name": name, "quantity": quantity}
        return None

    def update_product_quantity(self, product_id, quantity):
        if product_id not in self.inventory:
            return False
        self.inventory[product_id]["quantity"] = quantity
        return True

    def get_product_quantity(self, product_id):
        product = self.inventory.get(product_id)
        return product["quantity"] if product is not None else False

    def create_order(self, order_id, product_id, quantity):
        self.orders[order_id] = {
            "product_id": product_id,
            "quantity": quantity,
            "status": "pending",
        }
        return None

    def change_order_status(self, order_id, status):
        if order_id not in self.orders:
            return False
        self.orders[order_id]["status"] = status
        return True

    def track_order(self, order_id):
        return self.orders.get(order_id, False)
