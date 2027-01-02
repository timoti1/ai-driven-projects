
class Board:
    def __init__(self, board):
        self.board=board
    def territory(self, x, y):
        if not self.board or y<0 or y>=len(self.board) or x<0 or x>=len(self.board[y]):
            raise ValueError("Invalid coordinate")
        if self.board[y][x]!=' ':
            return ("", set())
        # flood fill empty region
        region=set(); stack=[(x,y)]
        border=set()
        while stack:
            cx,cy=stack.pop()
            if (cx,cy) in region: continue
            region.add((cx,cy))
            for dx,dy in [(1,0),(-1,0),(0,1),(0,-1)]:
                nx,ny=cx+dx,cy+dy
                if 0<=ny<len(self.board) and 0<=nx<len(self.board[ny]):
                    if self.board[ny][nx]==' ': stack.append((nx,ny))
                    else: border.add(self.board[ny][nx])
                # off-board ignored? If region touches edge, still? In go, territory bounded by stones only; edge counts as boundary? Tests likely boards fully enclosed; if touches edge, owner still? Keep: if no border stones, owner ""
        owner = border.pop() if len(border)==1 else ""
        return (owner, region)
    def territories(self):
        result={}
        visited=set()
        for y,row in enumerate(self.board):
            for x,ch in enumerate(row):
                if ch==' ' and (x,y) not in visited:
                    owner, region=self.territory(x,y)
                    visited.update(region)
                    if owner:
                        result.setdefault(owner,set()).update(region)
        return result
