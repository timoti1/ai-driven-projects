
def can_chain(dominoes):
    if not dominoes: return True
    # DFS using indices, try rotations
    def dfs(path, used, start_val, end_val):
        if len(path)==len(dominoes):
            return end_val==start_val
        for i,d in enumerate(dominoes):
            if i in used: continue
            a,b=d
            if a==end_val:
                used.add(i); path.append(d)
                if dfs(path,used,start_val,b): return True
                path.pop(); used.remove(i)
            if b==end_val and a!=b:
                used.add(i); path.append((b,a))
                if dfs(path,used,start_val,a): return True
                path.pop(); used.remove(i)
        return False
    # try each as first, both orientations - but path orientation determined; first domino any, second must match its end
    for i,d in enumerate(dominoes):
        for first in [d,(d[1],d[0])]:
            if dfs([first],{i},first[0],first[1]): return True
    return False
