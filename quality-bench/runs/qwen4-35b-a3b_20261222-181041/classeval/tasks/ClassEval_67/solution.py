class Order:
    """
    The class manages restaurant orders by allowing the addition of dishes, calculation of the total cost, and checkout.
    """

    def __init__(self):
        """
        Initialize the order management system.
        """
        self.menu = []
        self.selected_dishes = []
        self.sales = {}

    def add_dish(self, dish):
        """
        Add the dish into selected_dishes if the dish count in the menu is valid.
        """
        for item in self.menu:
            if item['dish'] == dish['dish']:
                if dish['count'] <= 0 or dish['count'] > item['count']:
                    return False
                self.selected_dishes.append({
                    'dish': dish['dish'],
                    'count': dish['count'],
                    'price': dish['price'],
                })
                item['count'] -= dish['count']
                return True
        return False

    def calculate_total(self):
        """
        Calculate the total price of dishes that have been ordered.
        """
        total = 0.0
        for selected in self.selected_dishes:
            sales = self.sales.get(selected['dish'], 1.0)
            total += selected['count'] * selected['price'] * sales
        return total

    def checkout(self):
        """
        Check out the dishes ordered. Returns False if nothing was selected.
        """
        if not self.selected_dishes:
            return False
        return self.calculate_total()