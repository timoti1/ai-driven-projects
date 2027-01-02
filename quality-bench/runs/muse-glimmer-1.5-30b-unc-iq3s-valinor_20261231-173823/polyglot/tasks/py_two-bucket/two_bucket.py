def measure(bucket_one,bucket_two,goal,start_bucket):
    from collections import deque
    start=(bucket_one,0) if start_bucket==1 else (0,bucket_two)
    # BFS state (a,b,moves) with rule: not state where start bucket empty and other full after action
    def forbidden(a,b):
        if start_bucket==1 and a==0 and b==bucket_two: return True
        if start_bucket==2 and b==0 and a==bucket_one: return True
        return False
    q=deque(); q.append((start[0],start[1],1))
    seen=set([(start[0],start[1])])
    while q:
        a,b,m=q.popleft()
        if a==goal or b==goal:
            return (m, 1 if a==goal else 2, b if a==goal else a)
        for na,nb in [(bucket_one,b),(a,bucket_two),(0,b),(a,0),(max(0,a-(bucket_two-b)), min(bucket_two,a+b)),(min(bucket_one,a+b), max(0,b-(bucket_one-a)))]:
            if (na,nb) in seen or forbidden(na,nb): continue
            seen.add((na,nb)); q.append((na,nb,m+1))
    raise ValueError("impossible")
