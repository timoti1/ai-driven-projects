class Warehouse:

    def __init__(self):
        self.inventory = {}
        self.orders = {}

    def add_product(self, product_id, name, quantity):
        """Add a product to the inventory."""
        self.inventory[product_id] = {'name': name, 'quantity': quantity}

    def update_product_quantity(self, product_id, quantity):
        """Set the quantity of a product. Returns True if it exists."""
        if product_id not in self.inventory:
            return False
        self.inventory[product_id]['quantity'] = quantity
        return True

    def get_product_quantity(self, product_id):
        """Get the quantity of a product, or 0 if unknown."""
        if product_id not in self.inventory:
            return 0
        return self.inventory[product_id]['quantity']

    def create_order(self, order_id, product_id, quantity):
        """Create an order for a product."""
        self.orders[order_id] = {
            'product_id': product_id,
            'quantity': quantity,
            'status': 'pending',
        }
        if product_id in self.inventory:
            available = self.inventory[product_id]['quantity']
            self.inventory[product_id]['quantity'] = max(0, available - quantity)
        return True

    def change_order_status(self, order_id, status):
        """Change the status of an order."""
        if order_id not in self.orders:
            return False
        self.orders[order_id]['status'] = status
        return True

    def track_order(self, order_id):
        """Track an order and return its information."""
        return self.orders.get(order_id, False)