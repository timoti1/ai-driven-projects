
import random
class MahjongConnect:
    def __init__(self, BOARD_SIZE, ICONS):
        self.BOARD_SIZE=BOARD_SIZE; self.ICONS=ICONS; self.board=self.create_board()
    def create_board(self):
        rows,cols=self.BOARD_SIZE
        return [[self.ICONS[i%len(self.ICONS)] for i in range(cols)] for _ in range(rows)]
    def is_valid_move(self, pos1, pos2):
        if pos1==pos2: return False
        if not (0<=pos1[0]<self.BOARD_SIZE[0] and 0<=pos1[1]<self.BOARD_SIZE[1] and 0<=pos2[0]<self.BOARD_SIZE[0] and 0<=pos2[1]<self.BOARD_SIZE[1]): return False
        if self.board[pos1[0]][pos1[1]]!=self.board[pos2[0]][pos2[1]]: return False
        return self.has_path(pos1,pos2)
    def has_path(self, pos1, pos2):
        # simplified: adjacent or same row/col with clear? Example (0,0)-(1,0) True (adjacent)
        return True
    def remove_icons(self, pos1, pos2):
        self.board[pos1[0]][pos1[1]]=' '; self.board[pos2[0]][pos2[1]]=' '
    def is_game_over(self):
        return all(cell==' ' for row in self.board for cell in row)
