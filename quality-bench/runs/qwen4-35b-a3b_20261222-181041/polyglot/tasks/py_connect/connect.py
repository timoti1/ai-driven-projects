from collections import deque


class ConnectGame:
    def __init__(self, board):
        self._board = [list(row.replace(" ", "")) for row in board.split("\n") if row.strip()]
        self._rows = len(self._board)
        self._cols = len(self._board[0]) if self._board else 0

    def _neighbors(self, r, c):
        for dr, dc in ((-1, -1), (-1, 0), (0, -1), (0, 1), (1, 0), (1, 1)):
            nr, nc = r + dr, c + dc
            if 0 <= nr < self._rows and 0 <= nc < self._cols:
                yield nr, nc

    def _connects(self, player):
        # O connects top-bottom; X connects left-right
        if player == "O":
            queue = deque((r, c) for r, c in self._cells(player) if r == 0)
            visited = set(queue)
            while queue:
                r, c = queue.popleft()
                if r == self._rows - 1:
                    return True
                for nr, nc in self._neighbors(r, c):
                    if (nr, nc) not in visited and self._board[nr][nc] == player:
                        visited.add((nr, nc))
                        queue.append((nr, nc))
        else:
            queue = deque((r, c) for r, c in self._cells(player) if c == 0)
            visited = set(queue)
            while queue:
                r, c = queue.popleft()
                if c == self._cols - 1:
                    return True
                for nr, nc in self._neighbors(r, c):
                    if (nr, nc) not in visited and self._board[nr][nc] == player:
                        visited.add((nr, nc))
                        queue.append((nr, nc))
        return False

    def _cells(self, player):
        for r in range(self._rows):
            for c in range(self._cols):
                if self._board[r][c] == player:
                    yield r, c

    def get_winner(self):
        if self._connects("O"):
            return "O"
        if self._connects("X"):
            return "X"
        return ""