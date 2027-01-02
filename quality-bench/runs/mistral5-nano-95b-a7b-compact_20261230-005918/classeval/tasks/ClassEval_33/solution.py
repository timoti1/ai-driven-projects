class DiscountStrategy:
    """Calculate cart totals and apply the selected promotion."""

    def __init__(self, customer, cart, promotion=None):
        self.customer = customer
        self.cart = cart
        self.promotion = promotion
        self._total = self.total()

    def total(self):
        self._total = sum(item["quantity"] * item["price"] for item in self.cart)
        return self._total

    def due(self):
        total = self.total()
        if self.promotion is None:
            return total
        return total - self.promotion(self)

    @staticmethod
    def FidelityPromo(order):
        if order.customer.get("fidelity", 0) > 1000:
            return order.total() * 0.05
        return 0.0

    @staticmethod
    def BulkItemPromo(order):
        return sum(
            item["quantity"] * item["price"] * 0.10
            for item in order.cart if item["quantity"] >= 20
        )

    @staticmethod
    def LargeOrderPromo(order):
        if len(order.cart) >= 10:
            return order.total() * 0.07
        return 0.0
