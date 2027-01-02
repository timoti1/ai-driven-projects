import random
from collections import deque


class MahjongConnect:
    """
    MahjongConnect is a class representing a game board for Mahjong Connect with features like creating the board, checking valid moves, finding paths, removing icons, and checking if the game is over.
    """

    def __init__(self, BOARD_SIZE, ICONS):
        """
        initialize the board size and the icon list, create the game board.
        """
        self.BOARD_SIZE = BOARD_SIZE
        self.ICONS = ICONS
        self.board = self.create_board()

    def create_board(self):
        """
        create the game board with the given board size and icons.
        """
        rows, cols = self.BOARD_SIZE
        board = []
        for _ in range(rows):
            row = (self.ICONS * (cols // max(len(self.ICONS), 1) + 1))[:cols]
            board.append(list(row))
        return board

    def _in_range(self, pos):
        rows, cols = self.BOARD_SIZE
        x, y = pos
        return 0 <= x < rows and 0 <= y < cols

    def is_valid_move(self, pos1, pos2):
        """
        check if the move of two icons is valid.
        """
        if not self._in_range(pos1) or not self._in_range(pos2):
            return False
        if pos1 == pos2:
            return False
        x1, y1 = pos1
        x2, y2 = pos2
        if self.board[x1][y1] != self.board[x2][y2]:
            return False
        return self.has_path(pos1, pos2)

    def has_path(self, pos1, pos2):
        """
        check if there is a path between two icons through empty cells.
        """
        if not self._in_range(pos1) or not self._in_range(pos2):
            return False
        if pos1 == pos2:
            return False
        queue = deque([pos1])
        visited = {pos1}
        while queue:
            x, y = queue.popleft()
            if (x, y) == pos2:
                return True
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                nx, ny = x + dx, y + dy
                if not self._in_range((nx, ny)):
                    continue
                if (nx, ny) in visited:
                    continue
                if self.board[nx][ny] == ' ' or (nx, ny) == pos2:
                    visited.add((nx, ny))
                    queue.append((nx, ny))
        return False

    def remove_icons(self, pos1, pos2):
        """
        remove the connected icons on the game board.
        """
        x1, y1 = pos1
        x2, y2 = pos2
        self.board[x1][y1] = ' '
        self.board[x2][y2] = ' '

    def is_game_over(self):
        """
        Check if the game is over (no more icons on the board).
        """
        for row in self.board:
            for cell in row:
                if cell != ' ':
                    return False
        return True