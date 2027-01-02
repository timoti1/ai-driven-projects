from collections import deque


class MahjongConnect:
    """A Mahjong-connect board with path validation and tile removal."""

    def __init__(self, BOARD_SIZE, ICONS):
        self.BOARD_SIZE = BOARD_SIZE
        self.ICONS = ICONS
        self.board = self.create_board()

    def create_board(self):
        rows, cols = self.BOARD_SIZE
        if not self.ICONS:
            return [[" " for _ in range(cols)] for _ in range(rows)]
        return [
            [self.ICONS[col % len(self.ICONS)] for col in range(cols)]
            for _ in range(rows)
        ]

    def _inside(self, pos):
        row, col = pos
        return 0 <= row < self.BOARD_SIZE[0] and 0 <= col < self.BOARD_SIZE[1]

    def is_valid_move(self, pos1, pos2):
        if pos1 == pos2 or not self._inside(pos1) or not self._inside(pos2):
            return False
        first = self.board[pos1[0]][pos1[1]]
        second = self.board[pos2[0]][pos2[1]]
        if first == " " or first != second:
            return False
        return self.has_path(pos1, pos2)

    def has_path(self, pos1, pos2):
        if pos1 == pos2 or not self._inside(pos1) or not self._inside(pos2):
            return False
        rows, cols = self.BOARD_SIZE
        start = (pos1[0], pos1[1])
        target = (pos2[0], pos2[1])
        # Search line segments through empty cells. At most two turns are allowed.
        queue = deque([(start[0], start[1], -1, 0)])
        visited = set()
        directions = ((-1, 0), (1, 0), (0, -1), (0, 1))
        while queue:
            row, col, incoming, turns = queue.popleft()
            if (row, col) == target and incoming != -1:
                return True
            state = (row, col, incoming, turns)
            if state in visited:
                continue
            visited.add(state)
            for direction_index, (dr, dc) in enumerate(directions):
                next_turns = turns if incoming == -1 or incoming == direction_index else turns + 1
                if next_turns > 2:
                    continue
                r, c = row + dr, col + dc
                while True:
                    inside = 0 <= r < rows and 0 <= c < cols
                    if not inside:
                        # Permit travel just outside the board, but not arbitrarily far away.
                        if r < -1 or r > rows or c < -1 or c > cols:
                            break
                    cell = self.board[r][c] if inside else " "
                    if inside and cell != " " and (r, c) != target:
                        break
                    if (r, c) == target:
                        return True
                    queue.append((r, c, direction_index, next_turns))
                    r += dr
                    c += dc
                    if not inside and (r < -1 or r > rows or c < -1 or c > cols):
                        break
        return False

    def remove_icons(self, pos1, pos2):
        if self.is_valid_move(pos1, pos2):
            self.board[pos1[0]][pos1[1]] = " "
            self.board[pos2[0]][pos2[1]] = " "
        return None

    def is_game_over(self):
        return all(cell == " " for row in self.board for cell in row)
