class Board:
    """Count territories of each player in a Go game"""

    def __init__(self, board):
        self.board = board
        self.height = len(board)
        self.width = len(board[0]) if self.height else 0
        if any(len(row) != self.width for row in board):
            raise ValueError("board rows must have equal length")

    def territory(self, x, y):
        if not (0 <= x < self.width and 0 <= y < self.height):
            raise ValueError("Invalid coordinate")
        if self.board[y][x] != " ":
            return "", set()

        region = set()
        stack = [(x, y)]
        region.add((x, y))
        owners = set()
        neutral = False
        while stack:
            cx, cy = stack.pop()
            if cx == 0 or cy == 0 or cx == self.width - 1 or cy == self.height - 1:
                neutral = True
            for nx, ny in ((cx - 1, cy), (cx + 1, cy), (cx, cy - 1), (cx, cy + 1)):
                if not (0 <= nx < self.width and 0 <= ny < self.height):
                    neutral = True
                    continue
                cell = self.board[ny][nx]
                if cell in "BW":
                    owners.add(cell)
                elif (nx, ny) not in region:
                    region.add((nx, ny))
                    stack.append((nx, ny))

        if not neutral and len(owners) == 1:
            return owners.pop(), region
        return "", set()

    def territories(self):
        result = {"B": set(), "W": set(), "": set()}
        for y in range(self.height):
            for x in range(self.width):
                if self.board[y][x] == " ":
                    owner, coordinates = self.territory(x, y)
                    if coordinates:
                        result[owner].update(coordinates)
                    else:
                        # A neutral connected region is reported in full, even
                        # though an individual neutral query returns no territory.
                        region = set()
                        stack = [(x, y)]
                        region.add((x, y))
                        while stack:
                            cx, cy = stack.pop()
                            for nx, ny in ((cx - 1, cy), (cx + 1, cy), (cx, cy - 1), (cx, cy + 1)):
                                if (0 <= nx < self.width and 0 <= ny < self.height
                                        and self.board[ny][nx] == " " and (nx, ny) not in region):
                                    region.add((nx, ny))
                                    stack.append((nx, ny))
                        result[""].update(region)
        return result
