class StockPortfolioTracker:
    """Cash and stock portfolio accounting."""

    def __init__(self, cash_balance):
        self.portfolio = []
        self.cash_balance = cash_balance

    def add_stock(self, stock):
        existing = next((item for item in self.portfolio if item["name"] == stock["name"]), None)
        if existing is None:
            self.portfolio.append(dict(stock))
        else:
            existing["quantity"] += stock["quantity"]
            existing["price"] = stock["price"]
        return True

    def remove_stock(self, stock):
        for index, item in enumerate(self.portfolio):
            if item == stock or (item["name"] == stock["name"] and item["quantity"] >= stock["quantity"]):
                if item["quantity"] == stock["quantity"]:
                    self.portfolio.pop(index)
                else:
                    item["quantity"] -= stock["quantity"]
                return True
        return False

    def buy_stock(self, stock):
        cost = stock["price"] * stock["quantity"]
        if cost > self.cash_balance:
            return False
        self.cash_balance -= cost
        self.add_stock(stock)
        return True

    def sell_stock(self, stock):
        existing = next((item for item in self.portfolio if item["name"] == stock["name"]), None)
        if existing is None or existing["quantity"] < stock["quantity"]:
            return False
        self.cash_balance += stock["price"] * stock["quantity"]
        self.remove_stock(stock)
        return True

    def get_stock_value(self, stock):
        return stock["price"] * stock["quantity"]

    def calculate_portfolio_value(self):
        return self.cash_balance + sum(self.get_stock_value(stock) for stock in self.portfolio)

    def get_portfolio_summary(self):
        return self.calculate_portfolio_value(), [
            {"name": stock["name"], "value": self.get_stock_value(stock)}
            for stock in self.portfolio
        ]
