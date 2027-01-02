class DiscountStrategy:
    def __init__(self, customer, cart, promotion=None):
        self.customer=customer; self.cart=cart; self.promotion=promotion; self.total()
    def total(self): return sum(item['quantity']*item['price'] for item in self.cart)
    def due(self):
        t=self.total()
        if self.promotion: return t-self.promotion(self)
        return t
    @staticmethod
    def FidelityPromo(order):
        return order.total()*0.05 if order.customer.get('fidelity',0)>1000 else 0.0
    @staticmethod
    def BulkItemPromo(order):
        return sum(item['quantity']*item['price']*0.10 for item in order.cart if item['quantity']>=20)
    @staticmethod
    def LargeOrderPromo(order):
        return order.total()*0.07 if len(order.cart)>=10 else 0.0
