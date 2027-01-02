
class Order:
    def __init__(self): self.menu=[]; self.selected_dishes=[]; self.sales={}
    def add_dish(self, dish):
        for item in self.menu:
            if item['dish']==dish.get('dish') and item['count']>=dish.get('count',0):
                item['count']-=dish['count']; self.selected_dishes.append(dish); return True
        return False
    def calculate_total(self):
        total=0.0
        for d in self.selected_dishes:
            total+=d['price']*d['count']*self.sales.get(d['dish'],1.0)
        return float(total)
    def checkout(self):
        if not self.selected_dishes: return False
        return self.calculate_total()
