class Board:
    def __init__(self, board):
        self.board=board
    def territory(self,x,y):
        # x column, y row
        if self.board[y][x]!=" ": return ("",set())
        seen=set(); stack=[(x,y)]
        while stack:
            cx,cy=stack.pop()
            if (cx,cy) in seen: continue
            seen.add((cx,cy))
            for dx,dy in [(1,0),(-1,0),(0,1),(0,-1)]:
                nx,ny=cx+dx,cy+dy
                if 0<=ny<len(self.board) and 0<=nx<len(self.board[ny]) and self.board[ny][nx]==" " and (nx,ny) not in seen: stack.append((nx,ny))
        owners=set()
        for cx,cy in seen:
            for dx,dy in [(1,0),(-1,0),(0,1),(0,-1)]:
                nx,ny=cx+dx,cy+dy
                if 0<=ny<len(self.board) and 0<=nx<len(self.board[ny]) and self.board[ny][nx] in "BW": owners.add(self.board[ny][nx])
        if len(owners)==1: return (owners.pop(), seen)
        return ("", set())
    def territories(self):
        result={"W":set(),"B":set(),"":set()}
        visited=set()
        for y,row in enumerate(self.board):
            for x,ch in enumerate(row):
                if ch==" " and (x,y) not in visited:
                    owner,terr=self.territory(x,y)
                    visited|=terr
                    result[owner]|=terr
        return result
