class TicTacToe:
    """A simple N x N tic tac toe board."""

    def __init__(self, N=3):
        self.board = [[' ' for _ in range(N)] for _ in range(N)]
        self.current_player = 'X'

    def make_move(self, row, col):
        """Place the current player's mark on an empty cell and switch players.

        :return: True when the move was valid, False otherwise.
        """
        size = len(self.board)
        if not 0 <= row < size or not 0 <= col < len(self.board[0]):
            return False
        if self.board[row][col] != ' ':
            return False
        self.board[row][col] = self.current_player
        self.current_player = 'O' if self.current_player == 'X' else 'X'
        return True

    def check_winner(self):
        """Return the mark of the winner, or None when there is none."""
        size = len(self.board)

        for row in self.board:
            if row[0] != ' ' and all(cell == row[0] for cell in row):
                return row[0]

        for col in range(size):
            column = [self.board[row][col] for row in range(size)]
            if column[0] != ' ' and all(cell == column[0] for cell in column):
                return column[0]

        diagonal = [self.board[i][i] for i in range(size)]
        if diagonal[0] != ' ' and all(cell == diagonal[0] for cell in diagonal):
            return diagonal[0]

        anti_diagonal = [self.board[i][size - 1 - i] for i in range(size)]
        if anti_diagonal[0] != ' ' and all(cell == anti_diagonal[0] for cell in anti_diagonal):
            return anti_diagonal[0]

        return None

    def is_board_full(self):
        """Return True when no empty cell is left on the board."""
        return all(cell != ' ' for row in self.board for cell in row)
