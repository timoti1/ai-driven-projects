class GomokuGame:

    def __init__(self, board_size):
        self.board_size = board_size
        self.board = [[' ' for _ in range(board_size)] for _ in range(board_size)]
        self.current_player = 'X'

    def make_move(self, row, col):
        pass

    def check_winner(self):
        pass

    def _check_five_in_a_row(self, row, col, direction):
        pass
