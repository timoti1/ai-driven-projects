from collections import deque


class EightPuzzle:
    def __init__(self, initial_state):
        self.initial_state = initial_state
        self.goal_state = [[1, 2, 3], [4, 5, 6], [7, 8, 0]]

    def find_blank(self, state):
        for i, row in enumerate(state):
            for j, value in enumerate(row):
                if value == 0:
                    return i, j
        return None

    def move(self, state, direction):
        new_state = [row[:] for row in state]
        blank = self.find_blank(new_state)
        if blank is None:
            return new_state
        i, j = blank
        destinations = {
            'up': (i - 1, j),
            'down': (i + 1, j),
            'left': (i, j - 1),
            'right': (i, j + 1),
        }
        if direction not in destinations:
            return new_state
        ni, nj = destinations[direction]
        if 0 <= ni < 3 and 0 <= nj < 3:
            new_state[i][j], new_state[ni][nj] = new_state[ni][nj], 0
        return new_state

    def get_possible_moves(self, state):
        i, j = self.find_blank(state)
        moves = []
        if i > 0:
            moves.append('up')
        if i < 2:
            moves.append('down')
        if j > 0:
            moves.append('left')
        if j < 2:
            moves.append('right')
        return moves

    def solve(self):
        initial = tuple(tuple(row) for row in self.initial_state)
        goal = tuple(tuple(row) for row in self.goal_state)
        if initial == goal:
            return []
        queue = deque([(initial, [])])
        visited = {initial}
        while queue:
            state, path = queue.popleft()
            board = [list(row) for row in state]
            for direction in self.get_possible_moves(board):
                new_board = self.move(board, direction)
                new_state = tuple(tuple(row) for row in new_board)
                if new_state in visited:
                    continue
                new_path = path + [direction]
                if new_state == goal:
                    return new_path
                visited.add(new_state)
                queue.append((new_state, new_path))
        return None
