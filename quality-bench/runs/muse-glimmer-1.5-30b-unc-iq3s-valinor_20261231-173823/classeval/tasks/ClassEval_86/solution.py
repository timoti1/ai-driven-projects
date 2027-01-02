class TicTacToe:
    def __init__(self, N=3): self.board=[[' ' for _ in range(N)] for _ in range(3)]; self.current_player='X'
    def make_move(self, row, col):
        if self.board[row][col]==' ': self.board[row][col]=self.current_player; self.current_player='O' if self.current_player=='X' else 'X'; return True
        return False
    def check_winner(self):
        n=len(self.board)
        for i in range(n):
            if self.board[i][0]!=' ' and all(self.board[i][j]==self.board[i][0] for j in range(n)): return self.board[i][0]
            if self.board[0][i]!=' ' and all(self.board[j][i]==self.board[0][i] for j in range(n)): return self.board[0][i]
        if self.board[0][0]!=' ' and all(self.board[i][i]==self.board[0][0] for i in range(n)): return self.board[0][0]
        if self.board[0][n-1]!=' ' and all(self.board[i][n-1-i]==self.board[0][n-1] for i in range(n)): return self.board[0][n-1]
        return None
    def is_board_full(self): return all(c!=' ' for row in self.board for c in row)
