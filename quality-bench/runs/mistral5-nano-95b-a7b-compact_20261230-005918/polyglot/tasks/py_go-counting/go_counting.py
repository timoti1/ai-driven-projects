class Board:
    """Count territories of each player in a Go game"""

    def __init__(self, board):
        self.board = board
        self.width = len(board[0]) if board else 0
        self.height = len(board)

    def _component(self, start):
        rows = self.board
        seen = {start}
        stack = [start]
        adjacent = set()
        while stack:
            x, y = stack.pop()
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                if not (0 <= nx < self.width and 0 <= ny < self.height):
                    continue
                value = rows[ny][nx]
                if value == ".":
                    if (nx, ny) not in seen:
                        seen.add((nx, ny))
                        stack.append((nx, ny))
                elif value in ("B", "W"):
                    adjacent.add(value)
        return seen, adjacent

    def territory(self, x, y):
        """Find the owner and the territories given a coordinate on the board"""
        if not (0 <= x < self.width and 0 <= y < self.height):
            raise ValueError("Invalid coordinate")
        if self.board[y][x] != ".":
            return "", set()
        component, adjacent = self._component((x, y))
        if len(adjacent) == 1:
            owner = next(iter(adjacent))
            return owner, component
        return "", set()

    def territories(self):
        """Find the owners and the territories of the whole board"""
        result = {"B": set(), "W": set(), "": set()}
        unseen = {(x, y) for y in range(self.height) for x in range(self.width)
                  if self.board[y][x] == "."}
        while unseen:
            start = next(iter(unseen))
            component, adjacent = self._component(start)
            unseen -= component
            if len(adjacent) == 1:
                result[next(iter(adjacent))] |= component
        return result
