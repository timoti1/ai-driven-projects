class ConnectGame:
    def __init__(self, board):
        self.board = board

    def get_winner(self):
        rows = self.board
        if not rows or not rows[0]:
            return None

        def neighbors(row, col):
            result = [(row, col - 1), (row, col + 1)]
            if row % 2 == 0:
                result.extend([(row - 1, col - 1), (row - 1, col),
                               (row + 1, col - 1), (row + 1, col)])
            else:
                result.extend([(row - 1, col), (row - 1, col + 1),
                               (row + 1, col), (row + 1, col + 1)])
            return [(r, c) for r, c in result
                    if 0 <= r < len(rows) and 0 <= c < len(rows[r])]

        def connected(player, sources, targets):
            seen = set(sources)
            stack = list(sources)
            while stack:
                cell = stack.pop()
                if cell in targets:
                    return True
                r, c = cell
                for neighbor in neighbors(r, c):
                    if neighbor not in seen and rows[neighbor[0]][neighbor[1]] == player:
                        seen.add(neighbor)
                        stack.append(neighbor)
            return False

        o_sources = {(0, c) for c in range(len(rows[0])) if rows[0][c] == "O"}
        o_targets = {(len(rows) - 1, c) for c in range(len(rows[-1])) if rows[-1][c] == "O"}
        if o_sources and connected("O", o_sources, o_targets):
            return "O"

        x_sources = {(r, 0) for r in range(len(rows)) if rows[r] and rows[r][0] == "X"}
        x_targets = {(r, len(rows[r]) - 1) for r in range(len(rows))
                     if rows[r] and rows[r][-1] == "X"}
        if x_sources and connected("X", x_sources, x_targets):
            return "X"
        return None
