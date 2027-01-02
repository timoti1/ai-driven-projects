class TicTacToe:
    """Tic-tac-toe moves, winner detection, and full-board checks."""

    def __init__(self, N=3):
        self.N = N
        self.board = [[' ' for _ in range(N)] for _ in range(3)]
        self.current_player = 'X'

    def make_move(self, row, col):
        if not (0 <= row < len(self.board) and 0 <= col < len(self.board[row])):
            return False
        if self.board[row][col] != ' ':
            return False
        self.board[row][col] = self.current_player
        self.current_player = 'O' if self.current_player == 'X' else 'X'
        return True

    def check_winner(self):
        size = len(self.board[0])
        lines = []
        lines.extend(self.board)
        lines.extend([list(column) for column in zip(*self.board)])
        if len(self.board) == size:
            lines.append([self.board[i][i] for i in range(size)])
            lines.append([self.board[i][size - 1 - i] for i in range(size)])
        for line in lines:
            if all(cell == line[0] and cell != ' ' for cell in line):
                return line[0]
        return None

    def is_board_full(self):
        return all(cell != ' ' for row in self.board for cell in row)
