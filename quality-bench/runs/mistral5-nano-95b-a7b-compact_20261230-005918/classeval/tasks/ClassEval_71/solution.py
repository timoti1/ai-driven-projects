class PushBoxGame:
    """A sokoban/push-box board."""

    def __init__(self, map):
        self.map = map
        self.player_row = 0
        self.player_col = 0
        self.targets = []
        self.boxes = []
        self.target_count = 0
        self.is_game_over = False
        self.init_game()

    def init_game(self):
        self.targets = []
        self.boxes = []
        self.target_count = 0
        for row in range(len(self.map)):
            for col in range(len(self.map[row])):
                cell = self.map[row][col]
                if cell in (".", "*", "+"):
                    self.targets.append((row, col))
                    self.target_count += 1
                if cell in ("$", "*"):
                    self.boxes.append((row, col))
                if cell in ("@", "+"):
                    self.player_row, self.player_col = row, col
        self.is_game_over = False

    def check_win(self):
        target_set = set(self.targets)
        self.is_game_over = bool(self.targets) and all(box in target_set for box in self.boxes)
        return self.is_game_over

    def move(self, direction):
        offsets = {
            "up": (-1, 0), "down": (1, 0), "left": (0, -1), "right": (0, 1),
            "U": (-1, 0), "D": (1, 0), "L": (0, -1), "R": (0, 1),
        }
        if isinstance(direction, (tuple, list)):
            dr, dc = direction
        else:
            dr, dc = offsets.get(direction, (0, 0))
        if dr == 0 and dc == 0:
            return False
        new_row, new_col = self.player_row + dr, self.player_col + dc
        if not (0 <= new_row < len(self.map) and 0 <= new_col < len(self.map[new_row])):
            return False
        if self.map[new_row][new_col] == "#":
            return False
        box_index = next((i for i, box in enumerate(self.boxes) if box == (new_row, new_col)), None)
        if box_index is not None:
            beyond_row, beyond_col = new_row + dr, new_col + dc
            if not (0 <= beyond_row < len(self.map) and 0 <= beyond_col < len(self.map[beyond_row])):
                return False
            if self.map[beyond_row][beyond_col] == "#":
                return False
            if (beyond_row, beyond_col) in self.boxes:
                return False
            self.boxes[box_index] = (beyond_row, beyond_col)
        self.player_row, self.player_col = new_row, new_col
        return True
