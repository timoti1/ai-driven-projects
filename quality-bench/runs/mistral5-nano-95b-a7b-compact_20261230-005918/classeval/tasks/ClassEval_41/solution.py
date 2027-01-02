class GomokuGame:
    """A rectangular Gomoku board with alternating X and O players."""

    def __init__(self, board_size):
        self.board_size = board_size
        self.board = [[' ' for _ in range(board_size)] for _ in range(board_size)]
        self.current_player = 'X'

    def make_move(self, row, col):
        if not (0 <= row < self.board_size and 0 <= col < self.board_size):
            return False
        if self.board[row][col] != ' ':
            return False
        self.board[row][col] = self.current_player
        self.current_player = 'O' if self.current_player == 'X' else 'X'
        return True

    def check_winner(self):
        for row in range(self.board_size):
            for col in range(self.board_size):
                if self.board[row][col] == ' ':
                    continue
                for direction in ((0, 1), (1, 0), (1, 1), (1, -1)):
                    if self._check_five_in_a_row(row, col, direction):
                        return self.board[row][col]
        return None

    def _check_five_in_a_row(self, row, col, direction):
        player = self.board[row][col]
        dr, dc = direction
        count = 1
        for sign in (-1, 1):
            r, c = row + sign * dr, col + sign * dc
            while 0 <= r < self.board_size and 0 <= c < self.board_size and self.board[r][c] == player:
                count += 1
                r += sign * dr
                c += sign * dc
        return count >= 5
