
class DiscountStrategy:
    def __init__(self, customer, cart, promotion=None):
        self.customer=customer; self.cart=cart; self.promotion=promotion
        self.total()
    def total(self):
        return sum(item.get('quantity',0)*item.get('price',0) for item in self.cart)
    def due(self):
        t=self.total()
        if self.promotion: t-=self.promotion(self)
        return round(t,2) if isinstance(t,float) else t
    @staticmethod
    def FidelityPromo(order):
        if order.customer.get('fidelity',0)>1000: return order.total()*0.05
        return 0.0
    @staticmethod
    def BulkItemPromo(order):
        return sum(item.get('quantity',0)*item.get('price',0)*0.10 for item in order.cart if item.get('quantity',0)>=20)
    @staticmethod
    def LargeOrderPromo(order):
        if len(order.cart)>=10: return order.total()*0.07
        return 0.0
