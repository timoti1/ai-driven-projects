class PushBoxGame:
    """A small push-the-box (sokoban style) game played on a grid."""

    WALL = ('#', '1', 1)
    EMPTY = (' ', '.', '0', 0)
    PLAYER = ('P', 'p', '@', '2', 2)
    BOX = ('B', 'b', '$', '3', 3)
    TARGET = ('T', 't', '.', 'X', 'x', '4', 4)

    MOVES = {
        'up': (-1, 0),
        'down': (1, 0),
        'left': (0, -1),
        'right': (0, 1),
    }

    def __init__(self, map):
        self.map = map
        self.player_row = 0
        self.player_col = 0
        self.targets = []
        self.boxes = []
        self.target_count = 0
        self.is_game_over = False
        self.init_game()

    # ------------------------------------------------------------------ helpers
    def _rows(self):
        return len(self.map)

    def _cols(self):
        return len(self.map[0]) if self.map and hasattr(self.map[0], '__len__') else 0

    def _in_range(self, row, col):
        return 0 <= row < self._rows() and 0 <= col < self._cols()

    def _cell(self, row, col):
        return self.map[row][col]

    def _is_wall(self, row, col):
        if not self._in_range(row, col):
            return True
        return self._cell(row, col) in self.WALL

    def set_cell(self, row, col, value):
        self.map[row][col] = value

    # -------------------------------------------------------------------- game
    def init_game(self):
        """Locate the player, the boxes and the targets on the map."""
        self.targets = []
        self.boxes = []
        for row in range(self._rows()):
            for col in range(self._cols()):
                cell = self._cell(row, col)
                if cell in self.PLAYER:
                    self.player_row, self.player_col = row, col
                elif cell in self.BOX:
                    self.boxes.append((row, col))
                elif cell in self.TARGET:
                    self.targets.append((row, col))
        self.target_count = len(self.targets)
        self.is_game_over = self.check_win()
        return None

    def check_win(self):
        """Return True when every box stands on a target."""
        if self.target_count and all(box in self.targets for box in self.boxes) \
                and len(self.boxes) == self.target_count:
            self.is_game_over = True
            return True
        return False

    def move(self, direction):
        """Move the player one step in the given direction.

        :param direction: one of 'up', 'down', 'left', 'right'
        :return: True when the player (and maybe a box) moved, False otherwise
        """
        if self.is_game_over:
            return False
        if isinstance(direction, int):
            direction = list(self.MOVES)[direction]
        delta = self.MOVES.get(str(direction).lower())
        if delta is None:
            return False

        d_row, d_col = delta
        next_row = self.player_row + d_row
        next_col = self.player_col + d_col
        if self._is_wall(next_row, next_col):
            return False

        if (next_row, next_col) in self.boxes:
            after_row = next_row + d_row
            after_col = next_col + d_col
            if self._is_wall(after_row, after_col) or (after_row, after_col) in self.boxes:
                return False
            self.boxes.remove((next_row, next_col))
            self.boxes.append((after_row, after_col))

        self.player_row, self.player_col = next_row, next_col
        self.is_game_over = self.check_win()
        return True
