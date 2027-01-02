import random
class MahjongConnect:
    def __init__(self, BOARD_SIZE, ICONS): self.BOARD_SIZE=BOARD_SIZE; self.ICONS=ICONS; self.board=self.create_board()
    def create_board(self):
        rows, cols=self.BOARD_SIZE
        return [[self.ICONS[(r+c)%len(self.ICONS)] for c in range(cols)] for r in range(rows)]
    def is_valid_move(self, pos1, pos2):
        if pos1==pos2: return False
        r1,c1=pos1; r2,c2=pos2
        if not (0<=r1<len(self.board) and 0<=c1<len(self.board[0]) and 0<=r2<len(self.board) and 0<=c2<len(self.board[0])): return False
        if self.board[r1][c1]==' ' or self.board[r2][c2]==' ': return False
        if self.board[r1][c1]!=self.board[r2][c2]: return False
        return self.has_path(pos1,pos2)
    def has_path(self, pos1, pos2):
        # simple: same row/col with clear between, or L shape with one empty intermediate row/col
        r1,c1=pos1; r2,c2=pos2
        if r1==r2 and all(self.board[r1][c]==' ' for c in range(min(c1,c2)+1,max(c1,c2))): return True
        if c1==c2 and all(self.board[r][c1]==' ' for r in range(min(r1,r2)+1,max(r1,r2))): return True
        # one bend
        for r in range(len(self.board)):
            if self.board[r][c1]==' ' and self.board[r][c2]==' ' and r not in (r1,r2): pass
        # Check L: intermediate corners empty
        if self.board[r1][c2]==' ' or self.board[r2][c1]==' ': return True
        # adjacent
        if abs(r1-r2)+abs(c1-c2)==1: return True
        return False
    def remove_icons(self, pos1, pos2):
        if self.is_valid_move(pos1,pos2):
            self.board[pos1[0]][pos1[1]]=' '; self.board[pos2[0]][pos2[1]]=' '
    def is_game_over(self): return all(cell==' ' for row in self.board for cell in row)
