class Warehouse:

    def __init__(self):
        self.inventory = {}
        self.orders = {}

    def add_product(self, product_id, name, quantity):
        pass

    def update_product_quantity(self, product_id, quantity):
        pass

    def get_product_quantity(self, product_id):
        pass

    def create_order(self, order_id, product_id, quantity):
        pass

    def change_order_status(self, order_id, status):
        pass

    def track_order(self, order_id):
        pass
