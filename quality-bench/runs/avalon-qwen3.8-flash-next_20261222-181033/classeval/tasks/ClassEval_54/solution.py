import random


class MahjongConnect:
    """
    MahjongConnect is a class representing a game board for Mahjong Connect with features like creating the board, checking valid moves, finding paths, removing icons, and checking if the game is over.
    """

    def __init__(self, BOARD_SIZE, ICONS):
        """
        initialize the board size and the icon list, create the game board
        :param BOARD_SIZE: list of two integer numbers, representing the number of rows and columns of the game board
        :param ICONS: list of string, representing the icons
        """
        self.BOARD_SIZE = BOARD_SIZE
        self.ICONS = ICONS
        self.board = self.create_board()

    def create_board(self):
        """
        create the game board with the given board size and icons
        :return: 2-dimensional list, the game board
        """
        return [
            [random.choice(self.ICONS) for _ in range(self.BOARD_SIZE[1])]
            for _ in range(self.BOARD_SIZE[0])
        ]

    def _in_board(self, pos):
        return (
            0 <= pos[0] < self.BOARD_SIZE[0]
            and 0 <= pos[1] < self.BOARD_SIZE[1]
        )

    def _icon(self, pos):
        return self.board[pos[0]][pos[1]]

    @staticmethod
    def _is_empty(value):
        return value == ' ' or value == '' or value is None

    def is_valid_move(self, pos1, pos2):
        """
        check if the move of two icons is valid (i.e. positions are within the game board range, the two positions are not the same, the two positions have the same icon, and there is a valid path between the two positions)
        :param pos1: position tuple(x, y) of the first icon
        :param pos2: position tuple(x, y) of the second icon
        :return: True or False, representing whether the move of two icons is valid
        """
        if not self._in_board(pos1) or not self._in_board(pos2):
            return False
        if pos1 == pos2:
            return False
        icon = self._icon(pos1)
        if self._is_empty(icon) or icon != self._icon(pos2):
            return False
        return self.has_path(pos1, pos2)

    def has_path(self, pos1, pos2):
        """
        check if there is a path between two icons (at most two turns, only empty cells may be passed)
        :param pos1: position tuple(x, y) of the first icon
        :param pos2: position tuple(x, y) of the second icon
        :return: True or False, representing whether there is a path between two icons
        """
        if not self._in_board(pos1) or not self._in_board(pos2):
            return False
        if pos1 == pos2:
            return False

        rows, cols = self.BOARD_SIZE[0], self.BOARD_SIZE[1]
        directions = [(-1, 0), (1, 0), (0, -1), (0, 1)]

        # state: (row, col, direction, turns)
        best = {}
        queue = []
        for direction in directions:
            start_turns = 0
            state = (pos1[0], pos1[1], direction, start_turns)
            best[(pos1[0], pos1[1], direction)] = start_turns
            queue.append(state)

        while queue:
            row, col, direction, turns = queue.pop(0)
            nxt = (row + direction[0], col + direction[1])
            if not (0 <= nxt[0] < rows and 0 <= nxt[1] < cols):
                continue
            if nxt == pos2:
                return True
            if not self._is_empty(self.board[nxt[0]][nxt[1]]):
                continue
            for new_direction in directions:
                new_turns = turns + (0 if new_direction == direction else 1)
                if new_turns > 2:
                    continue
                key = (nxt[0], nxt[1], new_direction)
                if key in best and best[key] <= new_turns:
                    continue
                best[key] = new_turns
                queue.append((nxt[0], nxt[1], new_direction, new_turns))
        return False

    def remove_icons(self, pos1, pos2):
        """
        remove the connected icons on the game board
        :param pos1: position tuple(x, y) of the first icon to be removed
        :param pos2: position tuple(x, y) of the second icon to be removed
        :return: None
        """
        if self._in_board(pos1):
            self.board[pos1[0]][pos1[1]] = ' '
        if self._in_board(pos2):
            self.board[pos2[0]][pos2[1]] = ' '
        return None

    def is_game_over(self):
        """
        Check if the game is over (i.e., if there are no more icons on the game board)
        :return: True or False, representing whether the game is over
        """
        for row in self.board:
            for cell in row:
                if not self._is_empty(cell):
                    return False
        return True
