class PushBoxGame:

    def __init__(self, map):
        self.map = map
        self.player_row = 0
        self.player_col = 0
        self.targets = []
        self.boxes = []
        self.target_count = 0
        self.is_game_over = False
        self.init_game()

    def _at(self, row, col):
        if 0 <= row < len(self.map) and 0 <= col < len(self.map[row]):
            return self.map[row][col]
        return '#'

    def init_game(self):
        """
        Scan the map to locate the player, boxes and targets.
        """
        for r, row in enumerate(self.map):
            for c, ch in enumerate(row):
                if ch == '@':
                    self.player_row, self.player_col = r, c
                elif ch == '+':
                    self.player_row, self.player_col = r, c
                    self.targets.append((r, c))
                elif ch == '$':
                    self.boxes.append((r, c))
                elif ch == '*':
                    self.boxes.append((r, c))
                    self.targets.append((r, c))
                elif ch == '.':
                    self.targets.append((r, c))
        self.target_count = len(self.targets)

    def check_win(self):
        """
        Check whether every box is on a target.
        """
        won = all(box in self.targets for box in self.boxes) and len(self.boxes) == self.target_count
        if won:
            self.is_game_over = True
        return won

    def move(self, direction):
        """
        Move the player in the given direction, pushing a box if needed.
        """
        deltas = {'up': (-1, 0), 'down': (1, 0), 'left': (0, -1), 'right': (0, 1)}
        if direction not in deltas:
            return False
        dr, dc = deltas[direction]
        nr, nc = self.player_row + dr, self.player_col + dc
        if self._at(nr, nc) == '#':
            return False
        if (nr, nc) in self.boxes:
            br, bc = nr + dr, nc + dc
            if self._at(br, bc) == '#' or (br, bc) in self.boxes:
                return False
            self.boxes.remove((nr, nc))
            self.boxes.append((br, bc))
        self.player_row, self.player_col = nr, nc
        self.check_win()
        return True