class GomokuGame:
    def __init__(self, board_size): self.board_size=board_size; self.board=[[' ' for _ in range(board_size)] for _ in range(board_size)]; self.current_player='X'
    def make_move(self, row, col):
        if not (0<=row<self.board_size and 0<=col<self.board_size) or self.board[row][col]!=' ': return False
        self.board[row][col]=self.current_player; self.current_player='O' if self.current_player=='X' else 'X'; return True
    def check_winner(self):
        for r in range(self.board_size):
            for c in range(self.board_size):
                if self.board[r][c]!=' ' and self._check_five_in_a_row(r,c,(0,1)) or self.board[r][c]!=' ' and self._check_five_in_a_row(r,c,(1,0)) or self.board[r][c]!=' ' and self._check_five_in_a_row(r,c,(1,1)) or self.board[r][c]!=' ' and self._check_five_in_a_row(r,c,(1,-1)):
                    return self.board[r][c]
        return None
    def _check_five_in_a_row(self, row, col, direction):
        p=self.board[row][col]
        if p==' ': return False
        count=0
        for k in range(5):
            r=row+direction[0]*k; c=col+direction[1]*k
            if 0<=r<self.board_size and 0<=c<self.board_size and self.board[r][c]==p: count+=1
            else: break
        return count>=5
