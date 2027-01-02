
class ConnectGame:
    def __init__(self, board):
        self.board=board
    def get_winner(self):
        rows=len(self.board)
        if rows==0: return ""
        cols=max(len(r) for r in self.board)
        def has(ch, start_pred, end_pred):
            seen=set(); stack=[]
            for r in range(rows):
                for c,ch2 in enumerate(self.board[r]):
                    if ch2==ch and start_pred(r,c): stack.append((r,c))
            while stack:
                r,c=stack.pop()
                if (r,c) in seen: continue
                seen.add((r,c))
                if end_pred(r,c): return True
                for dr,dc in [(0,1),(0,-1),(1,0),(-1,0),(1,1),(-1,-1)]:
                    nr,nc=r+dr,c+dc
                    if 0<=nr<rows and 0<=nc<len(self.board[nr]) and self.board[nr][nc]==ch and (nr,nc) not in seen:
                        stack.append((nr,nc))
            return False
        if has('O', lambda r,c: r==0, lambda r,c: r==rows-1): return "O"
        if has('X', lambda r,c: c==0, lambda r,c: c==len(self.board[r])-1): return "X"
        return ""
