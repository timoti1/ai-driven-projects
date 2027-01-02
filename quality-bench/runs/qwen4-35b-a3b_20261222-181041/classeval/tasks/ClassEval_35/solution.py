from collections import deque


class EightPuzzle:
    """
    This class is an implementation of the classic 8-puzzle game, including methods for finding the blank tile, making moves, getting possible moves, and solving the puzzle using a breadth-first search algorithm.
    """

    def __init__(self, initial_state):
        """
        Initializing the initial state of Eight Puzzle Game.
        """
        self.initial_state = initial_state
        self.goal_state = [[1, 2, 3], [4, 5, 6], [7, 8, 0]]

    def find_blank(self, state):
        """
        Find the blank position (0) of the current state.
        """
        for i, row in enumerate(state):
            for j, value in enumerate(row):
                if value == 0:
                    return i, j

    def move(self, state, direction):
        """
        Move the blank block in the given direction.
        """
        deltas = {'up': (-1, 0), 'down': (1, 0), 'left': (0, -1), 'right': (0, 1)}
        if direction not in deltas:
            return None
        i, j = self.find_blank(state)
        di, dj = deltas[direction]
        ni, nj = i + di, j + dj
        if not (0 <= ni < 3 and 0 <= nj < 3):
            return None
        new_state = [row[:] for row in state]
        new_state[i][j], new_state[ni][nj] = new_state[ni][nj], new_state[i][j]
        return new_state

    def get_possible_moves(self, state):
        """
        Find all possible moving directions according to the current state.
        """
        i, j = self.find_blank(state)
        moves = []
        for direction, (di, dj) in [('up', (-1, 0)), ('down', (1, 0)), ('left', (0, -1)), ('right', (0, 1))]:
            if 0 <= i + di < 3 and 0 <= j + dj < 3:
                moves.append(direction)
        return moves

    def solve(self):
        """
        Use BFS algorithm to find the path solution which makes the initial
        state reach the goal state.
        """
        start = [row[:] for row in self.initial_state]
        seen = {tuple(map(tuple, start))}
        queue = deque([(start, [])])
        while queue:
            state, path = queue.popleft()
            if state == self.goal_state:
                return path
            for direction in self.get_possible_moves(state):
                new_state = self.move(state, direction)
                key = tuple(map(tuple, new_state))
                if key not in seen:
                    seen.add(key)
                    queue.append((new_state, path + [direction]))
        return []