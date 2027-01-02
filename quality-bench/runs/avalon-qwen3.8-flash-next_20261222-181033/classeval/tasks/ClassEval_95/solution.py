class Warehouse:
    """A tiny warehouse holding products and customer orders."""

    def __init__(self):
        self.inventory = {}
        self.orders = {}

    def add_product(self, product_id, name, quantity):
        """Add a product to the inventory."""
        self.inventory[product_id] = {'name': name, 'quantity': quantity}
        return None

    def update_product_quantity(self, product_id, quantity):
        """Set the stock of a product. Returns False for unknown products."""
        if product_id not in self.inventory:
            return False
        self.inventory[product_id]['quantity'] = quantity
        return True

    def get_product_quantity(self, product_id):
        """Return the amount of products in stock (0 when unknown)."""
        product = self.inventory.get(product_id)
        if product is None:
            return 0
        return product['quantity']

    def create_order(self, order_id, product_id, quantity):
        """Create a new order for the given product and quantity."""
        self.orders[order_id] = {
            'order_id': order_id,
            'product_id': product_id,
            'quantity': quantity,
            'status': 'pending',
        }
        return self.orders[order_id]

    def change_order_status(self, order_id, status):
        """Change the status of an existing order. Returns False for unknown orders."""
        if order_id not in self.orders:
            return False
        self.orders[order_id]['status'] = status
        return True

    def track_order(self, order_id):
        """Return the order with the given id, or None when it does not exist."""
        return self.orders.get(order_id)
