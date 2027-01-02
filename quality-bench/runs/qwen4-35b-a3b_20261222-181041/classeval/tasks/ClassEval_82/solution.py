class StockPortfolioTracker:
    """
    This is a class as StockPortfolioTracker that allows to add stocks, remove stocks, buy stocks, sell stocks, calculate the total value of the portfolio, and obtain a summary of the portfolio.
    """

    def __init__(self, cash_balance):
        """
        Initialize the StockPortfolioTracker class with a cash balance and an empty portfolio.
        """
        self.portfolio = []
        self.cash_balance = cash_balance

    def add_stock(self, stock):
        """
        Add a stock to the portfolio.
        """
        self.portfolio.append(stock)

    def remove_stock(self, stock):
        """
        Remove a stock from the portfolio.
        """
        for existing in self.portfolio:
            if existing['name'] == stock['name']:
                self.portfolio.remove(existing)
                return True
        return False

    def buy_stock(self, stock):
        """
        Buy a stock and add it to the portfolio.
        """
        cost = stock['price'] * stock['quantity']
        if cost > self.cash_balance:
            return False
        self.cash_balance -= cost
        self.portfolio.append(stock)
        return True

    def sell_stock(self, stock):
        """
        Sell a stock and add the cash to the cash balance.
        """
        for existing in self.portfolio:
            if existing['name'] == stock['name'] and existing['quantity'] >= stock['quantity']:
                existing['quantity'] -= stock['quantity']
                if existing['quantity'] == 0:
                    self.portfolio.remove(existing)
                self.cash_balance += stock['price'] * stock['quantity']
                return True
        return False

    def calculate_portfolio_value(self):
        """
        Calculate the total value of the portfolio.
        """
        return float(sum(stock['price'] * stock['quantity'] for stock in self.portfolio))

    def get_portfolio_summary(self):
        """
        Get a summary of the portfolio: total value and per-stock values.
        """
        return self.calculate_portfolio_value(), [
            {'name': stock['name'], 'value': stock['price'] * stock['quantity']}
            for stock in self.portfolio
        ]

    def get_stock_value(self, stock):
        """
        Get the value of a stock.
        """
        return float(stock['price'] * stock['quantity'])