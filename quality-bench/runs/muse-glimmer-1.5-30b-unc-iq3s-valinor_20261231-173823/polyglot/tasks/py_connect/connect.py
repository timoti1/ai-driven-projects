class ConnectGame:
    def __init__(self,board):
        self.board=[row.replace(" ", "") for row in board]
    def get_winner(self):
        rows=len(self.board); cols=max(len(r) for r in self.board)
        def check(p):
            for r in range(rows):
                for c in range(cols):
                    if c>=len(self.board[r]) or self.board[r][c]!=p: continue
                    # horizontal
                    if all(c+i<len(self.board[r]) and self.board[r][c+i]==p for i in range(4)): return True
                    # vertical
                    if all(r+i<rows and c<len(self.board[r+i]) and self.board[r+i][c]==p for i in range(4)): return True
                    # diag down-right
                    if all(r+i<rows and c+i<cols and c+i<len(self.board[r+i]) and self.board[r+i][c+i]==p for i in range(4)): return True
                    # diag down-left
                    if all(r+i<rows and c-i>=0 and c-i<len(self.board[r+i]) and self.board[r+i][c-i]==p for i in range(4)): return True
            return False
        if check("B"): return "B"
        if check("W"): return "W"
        return ""
