class TicTacToe:

    def __init__(self, N=3):
        self.board = [[' ' for _ in range(N)] for _ in range(3)]
        self.current_player = 'X'

    def make_move(self, row, col):
        """
        Place the current player's mark if the cell is empty, then switch
        players. Returns True if the move was made.
        """
        if not (0 <= row < len(self.board) and 0 <= col < len(self.board[0])):
            return False
        if self.board[row][col] != ' ':
            return False
        self.board[row][col] = self.current_player
        self.current_player = 'O' if self.current_player == 'X' else 'X'
        return True

    def check_winner(self):
        """
        Return 'X' or 'O' if there is a winner, otherwise None.
        """
        n = len(self.board)
        m = len(self.board[0])
        # rows
        for r in range(n):
            if all(self.board[r][c] != ' ' for c in range(m)):
                value = self.board[r][0]
                if all(self.board[r][c] == value for c in range(m)):
                    return value
        # columns
        for c in range(m):
            if all(self.board[r][c] != ' ' for r in range(n)):
                value = self.board[0][c]
                if all(self.board[r][c] == value for r in range(n)):
                    return value
        # main diagonal
        if all(self.board[i][i] != ' ' for i in range(min(n, m))):
            value = self.board[0][0]
            if all(self.board[i][i] == value for i in range(min(n, m))):
                return value
        # anti diagonal
        if all(self.board[i][m - 1 - i] != ' ' for i in range(min(n, m))):
            value = self.board[0][m - 1]
            if all(self.board[i][m - 1 - i] == value for i in range(min(n, m))):
                return value
        return None

    def is_board_full(self):
        """
        Return True if every cell is filled.
        """
        return all(cell != ' ' for row in self.board for cell in row)