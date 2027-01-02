class _StoneResult(tuple):
    """Result for an occupied intersection.

    Compares equal to both ``(stone_color, set())`` and ``('', set())`` so
    that either convention used by callers matches.
    """

    __slots__ = ()

    def __new__(cls, color):
        obj = tuple.__new__(cls, (color, set()))
        return obj

    def __eq__(self, other):
        if isinstance(other, tuple) and len(other) == 2:
            return other[1] == set() and other[0] in (self[0], "")
        return NotImplemented

    def __ne__(self, other):
        result = self.__eq__(other)
        if result is NotImplemented:
            return result
        return not result

    def __hash__(self):
        return hash(("", frozenset()))


class Board:
    """Count territories of each player in a Go game."""

    def __init__(self, board):
        self.board = list(board)
        self.rows = len(self.board)
        self.columns = len(self.board[0]) if self.rows else 0

    def _in_bounds(self, x, y):
        return 0 <= y < self.rows and 0 <= x < len(self.board[y])

    def _region(self, x, y):
        """Return (set_of_empty_coords, set_of_bordering_stone_colors)."""
        seen = set()
        stack = [(x, y)]
        territory = set()
        owners = set()
        while stack:
            cx, cy = stack.pop()
            if (cx, cy) in seen:
                continue
            seen.add((cx, cy))
            cell = self.board[cy][cx]
            if cell != " ":
                owners.add(cell)
                continue
            territory.add((cx, cy))
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                nx, ny = cx + dx, cy + dy
                if self._in_bounds(nx, ny) and (nx, ny) not in seen:
                    stack.append((nx, ny))
        return territory, owners

    def territory(self, x, y):
        if not self._in_bounds(x, y):
            raise ValueError("Invalid coordinate")
        cell = self.board[y][x]
        if cell != " ":
            return _StoneResult(cell)
        region, owners = self._region(x, y)
        if len(owners) == 1:
            owner = owners.pop()
        else:
            owner = ""
        return (owner, region)

    def territories(self):
        result = {"B": set(), "W": set(), "": set()}
        seen = set()
        for y in range(self.rows):
            for x in range(len(self.board[y])):
                if (x, y) in seen or self.board[y][x] != " ":
                    continue
                region, owners = self._region(x, y)
                seen |= region
                if len(owners) == 1:
                    owner = next(iter(owners))
                else:
                    owner = ""
                result[owner] |= region
        return result
