class DiscountStrategy:
    """
    This is a class that allows to use different discount strategy based on shopping credit or shopping cart in supermarket.
    """

    def __init__(self, customer, cart, promotion=None):
        """
        Initialize the DiscountStrategy with customer information, a cart of items, and an optional promotion.
        """
        self.customer = customer
        self.cart = cart
        self.promotion = promotion
        self.total()

    def total(self):
        """
        Calculate the total cost of items in the cart.
        """
        return sum(item['quantity'] * item['price'] for item in self.cart)

    def due(self):
        """
        Calculate the final amount to be paid after applying the discount.
        """
        discount = self.promotion(self) if self.promotion else 0.0
        return round(self.total() - discount, 2)

    @staticmethod
    def FidelityPromo(order):
        """
        Customers with over 1000 fidelity points enjoy a 5% discount on the entire order.
        """
        fidelity = order.customer.get('fidelity', 0) if isinstance(order.customer, dict) else getattr(order.customer, 'fidelity', 0)
        if fidelity > 1000:
            return round(order.total() * 0.05, 2)
        return 0.0

    @staticmethod
    def BulkItemPromo(order):
        """
        If the quantity of a single item reaches 20 or more, each such item enjoys a 10% discount.
        """
        discount = 0.0
        for item in order.cart:
            if item['quantity'] >= 20:
                discount += item['quantity'] * item['price'] * 0.1
        return round(discount, 2)

    @staticmethod
    def LargeOrderPromo(order):
        """
        If the number of different products reaches 10 or more, the entire order enjoys a 7% discount.
        """
        if len(order.cart) >= 10:
            return round(order.total() * 0.07, 2)
        return 0.0