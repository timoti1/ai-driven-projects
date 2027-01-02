class TicTacToe:
    def __init__(self, N=3):
        self.N = N
        self.board = [[' ' for _ in range(N)] for _ in range(N)]
        self.current_player = 'X'

    def make_move(self, row, col):
        if not (0 <= row < self.N and 0 <= col < self.N) or self.board[row][col] != ' ':
            return False
        self.board[row][col] = self.current_player
        self.current_player = 'O' if self.current_player == 'X' else 'X'
        return True

    def check_winner(self):
        n = self.N
        lines = self.board + [list(column) for column in zip(*self.board)]
        lines.append([self.board[i][i] for i in range(n)])
        lines.append([self.board[i][n - 1 - i] for i in range(n)])
        return any(line[0] != ' ' and all(cell == line[0] for cell in line) for line in lines)

    def is_board_full(self):
        return all(cell != ' ' for row in self.board for cell in row)
