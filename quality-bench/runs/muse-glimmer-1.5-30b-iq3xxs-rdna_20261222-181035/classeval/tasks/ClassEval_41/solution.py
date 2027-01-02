
class GomokuGame:
    def __init__(self, board_size):
        self.board_size=board_size; self.board=[[' ' for _ in range(board_size)] for _ in range(board_size)]; self.current_player='X'
    def make_move(self, row, col):
        if not (0<=row<self.board_size and 0<=col<self.board_size) or self.board[row][col]!=' ': return False
        self.board[row][col]=self.current_player
        if self.check_winner(): return True
        self.current_player='O' if self.current_player=='X' else 'X'
        return True
    def check_winner(self):
        for r in range(self.board_size):
            for c in range(self.board_size):
                if self.board[r][c]!=' ' and self._check_five_in_a_row(r,c,self.board[r][c]): return self.board[r][c]
        return None
    def _check_five_in_a_row(self, row, col, direction):
        # direction may be player symbol or direction tuple/str; handle both
        if isinstance(direction, str) and direction in ('X','O'):
            player=direction
            for dr,dc in [(0,1),(1,0),(1,1),(1,-1)]:
                cnt=1
                for s in (1,-1):
                    for k in range(1,5):
                        nr,nc=row+dr*k*s, col+dc*k*s
                        if 0<=nr<self.board_size and 0<=nc<self.board_size and self.board[nr][nc]==player: cnt+=1
                        else: break
                if cnt>=5: return True
            return False
        return False
