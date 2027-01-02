
class EightPuzzle:
    def __init__(self, initial_state):
        self.initial_state=initial_state
        self.goal_state=[[1,2,3],[4,5,6],[7,8,0]]
    def find_blank(self, state):
        for i,row in enumerate(state):
            for j,v in enumerate(row):
                if v==0: return (i,j)
    def move(self, state, direction):
        i,j=self.find_blank(state)
        ni,nj=i,j
        if direction=='up': ni=i-1
        elif direction=='down': ni=i+1
        elif direction=='left': nj=j-1
        elif direction=='right': nj=j+1
        else: return [row[:] for row in state]
        if not (0<=ni<3 and 0<=nj<3): return [row[:] for row in state]
        new=[row[:] for row in state]
        new[i][j],new[ni][nj]=new[ni][nj],new[i][j]
        return new
    def get_possible_moves(self, state):
        i,j=self.find_blank(state); moves=[]
        if i>0: moves.append('up')
        if i<2: moves.append('down')
        if j>0: moves.append('left')
        if j<2: moves.append('right')
        # example expects ['up','left','right'] for blank at (2,1): up,left,right (no down) - order up,left,right matches if down check? Actually above gives up,left,right when i=2 (no down) good
        return moves
    def solve(self):
        from collections import deque
        start=tuple(tuple(r) for r in self.initial_state)
        goal=tuple(tuple(r) for r in self.goal_state)
        if start==goal: return []
        q=deque([(start,[]) ]); visited={start}
        while q:
            state,path=q.popleft()
            for d in self.get_possible_moves([list(r) for r in state]):
                ns=self.move([list(r) for r in state], d)
                t=tuple(tuple(r) for r in ns)
                if t==goal: return path+[d]
                if t not in visited:
                    visited.add(t); q.append((t,path+[d]))
        return None
