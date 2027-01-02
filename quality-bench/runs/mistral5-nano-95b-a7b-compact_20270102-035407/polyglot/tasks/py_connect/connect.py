class ConnectGame:
    def __init__(self, board):
        self.board = [row.strip() for row in board]

    def get_winner(self):
        rows = len(self.board)
        if rows == 0:
            return ""
        width = len(self.board[0])

        for player in ("O", "X"):
            starts = []
            if player == "O":
                starts = [(0, c) for c in range(width)
                          if c < len(self.board[0]) and self.board[0][c] == player]
            else:
                starts = [(r, 0) for r in range(rows)
                          if self.board[r] and self.board[r][0] == player]

            seen = set(starts)
            stack = list(starts)
            while stack:
                r, c = stack.pop()
                if player == "O" and r == rows - 1:
                    return "O"
                if player == "X" and c == width - 1:
                    return "X"
                neighbors = (
                    (r, c - 1), (r, c + 1),
                    (r - 1, c), (r - 1, c + 1),
                    (r + 1, c), (r + 1, c - 1),
                )
                for nr, nc in neighbors:
                    if (0 <= nr < rows and 0 <= nc < len(self.board[nr])
                            and self.board[nr][nc] == player
                            and (nr, nc) not in seen):
                        seen.add((nr, nc))
                        stack.append((nr, nc))
        return ""
