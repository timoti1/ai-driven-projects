
class BookManagement:
    def __init__(self): self.inventory={}
    def add_book(self, title, quantity=1):
        self.inventory[title]=self.inventory.get(title,0)+quantity
        self.inventory=dict(sorted(self.inventory.items()))
    def remove_book(self, title, quantity):
        if title not in self.inventory or quantity<=0 or quantity>self.inventory[title]: raise ValueError("Invalid input")
        self.inventory[title]-=quantity
        if self.inventory[title]<=0: del self.inventory[title]
        self.inventory=dict(sorted(self.inventory.items()))
    def view_inventory(self): return dict(sorted(self.inventory.items()))
    def view_book_quantity(self, title): return self.inventory.get(title,0)
