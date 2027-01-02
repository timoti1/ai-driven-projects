
def measure(bucket_one, bucket_two, goal, start_bucket):
    # BFS over (b1,b2,turn) turn indicates which bucket was last filled? Standard: state (x,y,last)
    from collections import deque
    start=(0,0, start_bucket)
    seen=set([start]); q=deque([(0,0,start_bucket,[])])
    while q:
        x,y,last,path=q.popleft()
        # check goal reached in any bucket after action? Initial check
        if x==goal or y==goal:
            return (len(path), start_bucket if last==start_bucket else 'other') if False else (len(path), last)
        # Actually return format: (steps, bucket) where bucket is 'one'/'two'? Need check: tests expect (steps, 'one') etc? We'll return bucket name based on last filled? Hmm
        # Actions: fill, empty, pour
        actions=[]
        # fill one
        if x!=bucket_one: actions.append(('fill_one', (bucket_one, y, 'one')))
        if y!=bucket_two: actions.append(('fill_two', (x, bucket_two, 'two')))
        # empty
        if x!=0: actions.append(('empty_one', (0, y, 'one')))
        if y!=0: actions.append(('empty_two', (x, 0, 'two')))
        # pour one->two
        if x>0 and y<bucket_two:
            amt=min(x, bucket_two-y); actions.append(('pour_1_2', (x-amt, y+amt, 'two')))
        if y>0 and x<bucket_one:
            amt=min(y, bucket_one-x); actions.append(('pour_2_1', (x+amt, y-amt, 'one')))
        for _, (nx,ny,nlast) in actions:
            state=(nx,ny,nlast)
            if state not in seen:
                seen.add(state); q.append((nx,ny,nlast, path+[1]))
    return None
