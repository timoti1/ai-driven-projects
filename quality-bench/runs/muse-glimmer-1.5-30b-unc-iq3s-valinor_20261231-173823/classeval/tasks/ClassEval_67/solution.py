class Order:
    def __init__(self): self.menu=[]; self.selected_dishes=[]; self.sales={}
    def add_dish(self, dish):
        for m in self.menu:
            if m['dish']==dish['dish'] and m['count']>=dish['count']:
                m['count']-=dish['count']; self.selected_dishes.append(dish); return True
        return False
    def calculate_total(self):
        total=0.0
        for d in self.selected_dishes: total+=d['count']*d['price']*self.sales.get(d['dish'],1.0)
        return total
    def checkout(self):
        if not self.selected_dishes: return False
        return self.calculate_total()
