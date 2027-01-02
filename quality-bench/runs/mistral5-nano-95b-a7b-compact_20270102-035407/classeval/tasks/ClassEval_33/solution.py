class DiscountStrategy:
    def __init__(self, customer, cart, promotion=None):
        self.customer = customer
        self.cart = cart
        self.promotion = promotion
        self.total()

    def total(self):
        return sum(item['quantity'] * item['price'] for item in self.cart)

    def due(self):
        discount = self.promotion(self) if self.promotion else 0.0
        return self.total() - discount

    @staticmethod
    def FidelityPromo(order):
        if order.customer.get('fidelity', 0) > 1000:
            return order.total() * 0.05
        return 0.0

    @staticmethod
    def BulkItemPromo(order):
        discount = 0.0
        for item in order.cart:
            if item['quantity'] >= 20:
                discount += item['quantity'] * item['price'] * 0.10
        return discount

    @staticmethod
    def LargeOrderPromo(order):
        if len(order.cart) >= 10:
            return order.total() * 0.07
        return 0.0
