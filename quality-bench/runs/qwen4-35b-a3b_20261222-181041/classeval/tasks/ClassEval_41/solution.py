class GomokuGame:

    def __init__(self, board_size):
        self.board_size = board_size
        self.board = [[' ' for _ in range(board_size)] for _ in range(board_size)]
        self.current_player = 'X'

    def make_move(self, row, col):
        """
        Place the current player's stone at (row, col) if the cell is empty.
        Returns True if the move was made, False otherwise.
        """
        if not (0 <= row < self.board_size and 0 <= col < self.board_size):
            return False
        if self.board[row][col] != ' ':
            return False
        self.board[row][col] = self.current_player
        self.current_player = 'O' if self.current_player == 'X' else 'X'
        return True

    def check_winner(self):
        """
        Check the board for five in a row. Returns 'X' or 'O' if there is
        a winner, otherwise None.
        """
        directions = [(0, 1), (1, 0), (1, 1), (1, -1)]
        for row in range(self.board_size):
            for col in range(self.board_size):
                if self.board[row][col] == ' ':
                    continue
                for d in directions:
                    if self._check_five_in_a_row(row, col, d):
                        return self.board[row][col]
        return None

    def _check_five_in_a_row(self, row, col, direction):
        """
        Check whether there are five stones of the same player starting at
        (row, col) and going in the given direction (dr, dc).
        """
        dr, dc = direction
        player = self.board[row][col]
        for i in range(5):
            r = row + dr * i
            c = col + dc * i
            if not (0 <= r < self.board_size and 0 <= c < self.board_size):
                return False
            if self.board[r][c] != player:
                return False
        return True