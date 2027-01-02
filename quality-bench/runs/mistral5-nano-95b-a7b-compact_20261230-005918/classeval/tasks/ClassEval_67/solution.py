class Order:
    """Restaurant menu selections, sales-adjusted totals, and checkout."""

    def __init__(self):
        self.menu = []
        self.selected_dishes = []
        self.sales = {}

    def add_dish(self, dish):
        name = dish.get("dish")
        count = dish.get("count", 0)
        menu_item = next((item for item in self.menu if item.get("dish") == name), None)
        if menu_item is None or count <= 0 or count > menu_item.get("count", 0):
            return False
        if dish.get("price", menu_item.get("price")) != menu_item.get("price"):
            return False
        menu_item["count"] -= count
        self.selected_dishes.append({
            "dish": name, "count": count, "price": menu_item.get("price"),
        })
        return True

    def calculate_total(self):
        return sum(
            item["count"] * item["price"] * self.sales.get(item["dish"], 1)
            for item in self.selected_dishes
        )

    def checkout(self):
        if not self.selected_dishes:
            return False
        return self.calculate_total()
