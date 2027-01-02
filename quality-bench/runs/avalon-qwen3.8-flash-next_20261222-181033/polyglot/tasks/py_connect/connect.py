class ConnectGame:
    def __init__(self, board):
        if isinstance(board, (list, tuple)):
            lines = list(board)
        else:
            lines = board.strip("\n").split("\n")
        self.board = [row.strip().split() for row in lines]
        self.board = [row for row in self.board if row]

    def get_winner(self):
        board = self.board
        if not board:
            return ""
        for player in ("O", "X"):
            if self._connects(board, player):
                return player
        return ""

    def _connects(self, board, player):
        rows = len(board)
        cols = len(board[0])
        neighbors = [(-1, 0), (-1, 1), (0, -1), (0, 1), (1, -1), (1, 0)]

        if player == "O":
            start = [(0, c) for c in range(cols) if board[0][c] == player]
            goal = lambda r, c: r == rows - 1
        else:
            start = [(r, 0) for r in range(rows) if board[r][0] == player]
            goal = lambda r, c: c == cols - 1

        seen = set()
        stack = list(start)
        while stack:
            r, c = stack.pop()
            if (r, c) in seen:
                continue
            seen.add((r, c))
            if goal(r, c):
                return True
            for dr, dc in neighbors:
                nr, nc = r + dr, c + dc
                if 0 <= nr < rows and 0 <= nc < len(board[nr]):
                    if board[nr][nc] == player and (nr, nc) not in seen:
                        stack.append((nr, nc))
        return False
