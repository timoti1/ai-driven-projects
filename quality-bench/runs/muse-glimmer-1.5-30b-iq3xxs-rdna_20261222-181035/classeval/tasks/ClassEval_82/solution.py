
class StockPortfolioTracker:
    def __init__(self, cash_balance): self.portfolio=[]; self.cash_balance=cash_balance
    def add_stock(self, stock): self.portfolio.append(stock)
    def remove_stock(self, stock):
        if stock in self.portfolio: self.portfolio.remove(stock); return True
        return False
    def buy_stock(self, stock):
        cost=stock['price']*stock['quantity']
        if cost>self.cash_balance: return False
        self.cash_balance-=cost; self.portfolio.append(stock); return True
    def sell_stock(self, stock):
        if stock not in self.portfolio: return False
        self.portfolio.remove(stock); self.cash_balance+=stock['price']*stock['quantity']; return True
    def calculate_portfolio_value(self): return self.cash_balance+sum(s['price']*s['quantity'] for s in self.portfolio)
    def get_portfolio_summary(self): return (self.calculate_portfolio_value(), [{'name':s['name'],'value':s['price']*s['quantity']} for s in self.portfolio])
    def get_stock_value(self, stock): return stock['price']*stock['quantity']
