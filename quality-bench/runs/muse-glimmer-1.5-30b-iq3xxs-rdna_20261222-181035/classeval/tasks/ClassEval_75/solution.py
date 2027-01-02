
class ShoppingCart:
    def __init__(self): self.items={}
    def add_item(self, item, price, quantity=1):
        if item in self.items: self.items[item]['quantity']+=quantity; self.items[item]['price']=price
        else: self.items[item]={'price':price,'quantity':quantity}
    def remove_item(self, item, quantity=1):
        if item in self.items:
            self.items[item]['quantity']-=quantity
            if self.items[item]['quantity']<=0: del self.items[item]
    def view_items(self): return self.items
    def total_price(self): return float(sum(v['price']*v['quantity'] for v in self.items.values()))
