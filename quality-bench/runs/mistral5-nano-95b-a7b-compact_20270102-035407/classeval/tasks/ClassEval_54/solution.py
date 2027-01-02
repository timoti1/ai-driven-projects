import random
from collections import deque


class MahjongConnect:
    def __init__(self, BOARD_SIZE, ICONS):
        self.BOARD_SIZE = BOARD_SIZE
        self.ICONS = ICONS
        self.board = self.create_board()

    def create_board(self):
        rows, cols = self.BOARD_SIZE
        return [[self.ICONS[col % len(self.ICONS)] for col in range(cols)] for _ in range(rows)]

    def is_valid_move(self, pos1, pos2):
        rows, cols = self.BOARD_SIZE
        for row, col in (pos1, pos2):
            if not (0 <= row < rows and 0 <= col < cols):
                return False
        if pos1 == pos2 or self.board[pos1[0]][pos1[1]] == ' ':
            return False
        return self.board[pos1[0]][pos1[1]] == self.board[pos2[0]][pos2[1]] and self.has_path(pos1, pos2)

    def has_path(self, pos1, pos2):
        rows, cols = self.BOARD_SIZE
        start = (pos1[0], pos1[1])
        target = (pos2[0], pos2[1])
        queue = deque([(start[0], start[1], -1, -1)])
        visited = {(start[0], start[1], -1, -1)}
        while queue:
            row, col, direction, turns = queue.popleft()
            if (row, col) == target and direction != -1:
                return True
            for new_direction, (dr, dc) in enumerate(((0, 1), (1, 0), (0, -1), (-1, 0))):
                new_turns = turns + (1 if direction != -1 and direction != new_direction else 0)
                if new_turns > 2:
                    continue
                nr, nc = row + dr, col + dc
                if not (0 <= nr < rows and 0 <= nc < cols):
                    continue
                if (nr, nc) != target and self.board[nr][nc] != ' ':
                    continue
                state = (nr, nc, new_direction, new_turns)
                if state not in visited:
                    visited.add(state)
                    queue.append(state)
        return False

    def remove_icons(self, pos1, pos2):
        if self.is_valid_move(pos1, pos2):
            self.board[pos1[0]][pos1[1]] = ' '
            self.board[pos2[0]][pos2[1]] = ' '

    def is_game_over(self):
        return all(cell == ' ' for row in self.board for cell in row)
