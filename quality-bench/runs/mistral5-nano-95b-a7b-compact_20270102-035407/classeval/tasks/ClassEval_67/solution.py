class Order:
    def __init__(self):
        self.menu = []
        self.selected_dishes = []
        self.sales = {}

    def add_dish(self, dish):
        menu_item = next((item for item in self.menu if item['dish'] == dish['dish']), None)
        count = dish.get('count', 0)
        if menu_item is None or count <= 0 or count > menu_item['count']:
            return False
        menu_item['count'] -= count
        selected = {'dish': dish['dish'], 'count': count, 'price': menu_item['price']}
        existing = next((item for item in self.selected_dishes if item['dish'] == dish['dish']), None)
        if existing:
            existing['count'] += count
        else:
            self.selected_dishes.append(selected)
        return True

    def calculate_total(self):
        return sum(
            item['count'] * item['price'] * self.sales.get(item['dish'], 1)
            for item in self.selected_dishes
        )

    def checkout(self):
        if not self.selected_dishes:
            return False
        return self.calculate_total()
