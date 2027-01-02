
class TicTacToe:
    def __init__(self, N=3):
        self.N=N; self.board=[[' ' for _ in range(N)] for _ in range(N)]; self.current_player='X'
    def make_move(self, row, col):
        if not (0<=row<self.N and 0<=col<self.N) or self.board[row][col]!=' ': return False
        self.board[row][col]=self.current_player; self.current_player='O' if self.current_player=='X' else 'X'; return True
    def check_winner(self):
        lines=self.board+[list(r) for r in zip(*self.board)]+[[self.board[i][i] for i in range(self.N)],[self.board[i][self.N-1-i] for i in range(self.N)]]
        for line in lines:
            if line[0]!=' ' and all(v==line[0] for v in line): return line[0]
        return None
    def is_board_full(self): return all(c!=' ' for row in self.board for c in row)
