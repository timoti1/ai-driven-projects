class StockPortfolioTracker:
    def __init__(self, cash_balance):
        self.portfolio = []
        self.cash_balance = cash_balance

    def add_stock(self, stock):
        self.portfolio.append(stock.copy())

    def remove_stock(self, stock):
        if stock in self.portfolio:
            self.portfolio.remove(stock)
            return True
        return False

    def buy_stock(self, stock):
        cost = stock['price'] * stock['quantity']
        if cost > self.cash_balance:
            return False
        existing = next((item for item in self.portfolio if item['name'] == stock['name']), None)
        if existing:
            existing['quantity'] += stock['quantity']
            existing['price'] = stock['price']
        else:
            self.portfolio.append(stock.copy())
        self.cash_balance -= cost
        return True

    def sell_stock(self, stock):
        existing = next((item for item in self.portfolio if item['name'] == stock['name']), None)
        if existing is None or existing['quantity'] < stock['quantity']:
            return False
        existing['quantity'] -= stock['quantity']
        if existing['quantity'] == 0:
            self.portfolio.remove(existing)
        self.cash_balance += stock['price'] * stock['quantity']
        return True

    def calculate_portfolio_value(self):
        return self.cash_balance + sum(self.get_stock_value(stock) for stock in self.portfolio)

    def get_portfolio_summary(self):
        return self.calculate_portfolio_value(), [
            {'name': stock['name'], 'value': self.get_stock_value(stock)}
            for stock in self.portfolio
        ]

    def get_stock_value(self, stock):
        return stock['price'] * stock['quantity']
