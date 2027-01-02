from collections import deque


class EightPuzzle:
    """The classic 3 by 3 eight-puzzle."""

    def __init__(self, initial_state):
        self.initial_state = initial_state
        self.goal_state = [[1, 2, 3], [4, 5, 6], [7, 8, 0]]

    @staticmethod
    def _key(state):
        return tuple(tuple(row) for row in state)

    def find_blank(self, state):
        for i, row in enumerate(state):
            for j, value in enumerate(row):
                if value == 0:
                    return i, j
        return None

    def move(self, state, direction):
        new_state = [row[:] for row in state]
        i, j = self.find_blank(new_state)
        offsets = {"up": (-1, 0), "down": (1, 0), "left": (0, -1), "right": (0, 1)}
        if direction not in offsets:
            return new_state
        di, dj = offsets[direction]
        ni, nj = i + di, j + dj
        if not (0 <= ni < 3 and 0 <= nj < 3):
            return new_state
        new_state[i][j], new_state[ni][nj] = new_state[ni][nj], new_state[i][j]
        return new_state

    def get_possible_moves(self, state):
        i, j = self.find_blank(state)
        moves = []
        if i > 0:
            moves.append("up")
        if i < 2:
            moves.append("down")
        if j > 0:
            moves.append("left")
        if j < 2:
            moves.append("right")
        return moves

    def solve(self):
        goal = self._key(self.goal_state)
        start = self._key(self.initial_state)
        if start == goal:
            return []
        queue = deque([(self.initial_state, [])])
        visited = {start}
        while queue:
            state, path = queue.popleft()
            for direction in self.get_possible_moves(state):
                new_state = self.move(state, direction)
                key = self._key(new_state)
                if key in visited:
                    continue
                new_path = path + [direction]
                if key == goal:
                    return new_path
                visited.add(key)
                queue.append((new_state, new_path))
        return None
