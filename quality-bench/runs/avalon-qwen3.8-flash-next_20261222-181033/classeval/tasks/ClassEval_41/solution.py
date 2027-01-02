class GomokuGame:
    """A simple Gomoku (five in a row) game on a square board."""

    DIRECTIONS = {
        'horizontal': (0, 1),
        'right': (0, 1),
        'vertical': (1, 0),
        'down': (1, 0),
        'diagonal': (1, 1),
        'diagonal_down_right': (1, 1),
        'antidiagonal': (1, -1),
        'diagonal_down_left': (1, -1),
    }

    def __init__(self, board_size):
        self.board_size = board_size
        self.board = [[' ' for _ in range(board_size)] for _ in range(board_size)]
        self.current_player = 'X'

    def make_move(self, row, col):
        """Place the current player's mark on the given cell and switch players.

        Returns True when the move was made, False when the cell is invalid or taken.
        """
        if not self.is_valid_move(row, col):
            return False
        if self.board[row][col] != ' ':
            return False
        self.board[row][col] = self.current_player
        self.current_player = 'O' if self.current_player == 'X' else 'X'
        return True

    def is_valid_move(self, row, col):
        """Whether the given coordinates lie inside the board."""
        return 0 <= row < self.board_size and 0 <= col < self.board_size

    def check_winner(self):
        """Return the mark of the player with five in a row, or None when there is none."""
        for row in range(self.board_size):
            for col in range(self.board_size):
                player = self.board[row][col]
                if player == ' ' or player is None:
                    continue
                for direction in ((0, 1), (1, 0), (1, 1), (1, -1)):
                    if self._count_in_direction(row, col, direction, player) >= 5:
                        return player
        return None

    def _check_five_in_a_row(self, row, col, direction):
        """Count the number of consecutive stones of the player standing at (row, col).

        `direction` may be a (delta_row, delta_col) tuple or one of the direction names.
        The count includes the stone at (row, col) and extends in both directions.
        """
        delta = self._as_delta(direction)
        player = self.board[row][col] if self.is_valid_move(row, col) else ' '
        if player == ' ' or player is None:
            return 0
        return self._count_in_direction(row, col, delta, player)

    def _count_in_direction(self, row, col, delta, player):
        dr, dc = delta
        count = 1
        r, c = row + dr, col + dc
        while self.is_valid_move(r, c) and self.board[r][c] == player:
            count += 1
            r += dr
            c += dc
        r, c = row - dr, col - dc
        while self.is_valid_move(r, c) and self.board[r][c] == player:
            count += 1
            r -= dr
            c -= dc
        return count

    @classmethod
    def _as_delta(cls, direction):
        if isinstance(direction, str):
            return cls.DIRECTIONS.get(direction.lower(), (0, 1))
        if isinstance(direction, (tuple, list)) and len(direction) == 2:
            return int(direction[0]), int(direction[1])
        return (0, 1)
