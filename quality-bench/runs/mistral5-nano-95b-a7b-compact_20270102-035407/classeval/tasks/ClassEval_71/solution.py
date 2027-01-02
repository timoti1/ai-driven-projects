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

    def init_game(self):
        self.targets = []
        self.boxes = []
        for row, line in enumerate(self.map):
            values = line if isinstance(line, str) else line
            for col, cell in enumerate(values):
                if cell in ('P', '@'):
                    self.player_row, self.player_col = row, col
                elif cell in ('B', 'O', 'b'):
                    self.boxes.append((row, col))
                elif cell in ('T', '*', 't'):
                    self.targets.append((row, col))
        self.target_count = len(self.targets)
        self.is_game_over = self.check_win()

    def check_win(self):
        return bool(self.targets) and all(target in self.boxes for target in self.targets)

    def move(self, direction):
        if self.is_game_over:
            return False
        deltas = {'up': (-1, 0), 'down': (1, 0), 'left': (0, -1), 'right': (0, 1)}
        if direction not in deltas:
            return False
        dr, dc = deltas[direction]
        row, col = self.player_row + dr, self.player_col + dc
        if not (0 <= row < len(self.map) and 0 <= col < len(self.map[row])):
            return False
        if self.map[row][col] == '#':
            return False
        if (row, col) in self.boxes:
            next_row, next_col = row + dr, col + dc
            if not (0 <= next_row < len(self.map) and 0 <= next_col < len(self.map[next_row])):
                return False
            if self.map[next_row][next_col] == '#' or (next_row, next_col) in self.boxes:
                return False
            self.boxes.remove((row, col))
            self.boxes.append((next_row, next_col))
        self.player_row, self.player_col = row, col
        self.is_game_over = self.check_win()
        return True
