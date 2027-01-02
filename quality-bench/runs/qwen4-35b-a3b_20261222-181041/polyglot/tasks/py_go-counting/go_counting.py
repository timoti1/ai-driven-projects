class Board:
    """Count territories of each player in a Go game"""

    def __init__(self, board):
        self.board = board

    def _neighbors(self, x, y):
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            nx, ny = x + dx, y + dy
            if 0 <= ny < len(self.board) and 0 <= nx < len(self.board[ny]):
                yield nx, ny

    def territory(self, x, y):
        if not (0 <= y < len(self.board) and 0 <= x < len(self.board[y])):
            raise ValueError("Invalid coordinate")
        cell = self.board[y][x]
        if cell in ("W", "B"):
            return cell, set()
        # flood fill the empty region
        region = set()
        stack = [(x, y)]
        while stack:
            cx, cy = stack.pop()
            if (cx, cy) in region:
                continue
            region.add((cx, cy))
            for nx, ny in self._neighbors(cx, cy):
                if self.board[ny][nx] not in ("W", "B"):
                    stack.append((nx, ny))
        owners = {self.board[ny][nx] for cx, cy in region
                  for nx, ny in self._neighbors(cx, cy)
                  if self.board[ny][nx] in ("W", "B")}
        owner = owners.pop() if len(owners) == 1 else ""
        return owner, region

    def territories(self):
        result = {"W": set(), "B": set()}
        seen = set()
        for y, row in enumerate(self.board):
            for x, cell in enumerate(row):
                if cell not in ("W", "B") and (x, y) not in seen:
                    owner, region = self.territory(x, y)
                    seen |= region
                    if owner:
                        result[owner] |= region
        return result