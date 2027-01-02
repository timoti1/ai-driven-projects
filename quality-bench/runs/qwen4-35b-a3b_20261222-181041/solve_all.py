import os, base64, csv, tarfile, json
from collections import Counter, defaultdict
import heapq

R = '/tasks/terminal_sandboxes'

def solve_text(t):
    t = t.lower()
    if 'distinct ips have action' in t:
        ips = set()
        for l in open('fw.log'):
            p = l.split()
            if len(p) >= 2 and p[1] == 'BLOCK': ips.add(p[0])
        return len(ips)
    if 'missing' in t and 'nums.txt' in t:
        nums = [int(l) for l in open('nums.txt') if l.strip()]
        return sum(range(1, max(nums)+1)) - sum(nums)
    if 'appearing twice' in t:
        c = Counter(int(l) for l in open('nums.txt') if l.strip())
        return [n for n,k in c.items() if k==2][0]
    if 'shortest path' in t:
        g = defaultdict(dict)
        n = 30
        for l in open('edges.txt'):
            p = l.split()
            if len(p)>=3:
                a,b,w = int(p[0]),int(p[1]),int(p[2])
                g[a][b] = min(g[a].get(b, 10**9), w)
                g[b][a] = min(g[b].get(a, 10**9), w)
        dist = {0:0}; pq=[(0,0)]
        while pq:
            d,u = heapq.heappop(pq)
            if d > dist.get(u, 10**9): continue
            for v,w in g.get(u,{}).items():
                nd = d+w
                if nd < dist.get(v, 10**9):
                    dist[v]=nd; heapq.heappush(pq,(nd,v))
        return dist.get(29,-1)
    if 'data.b64' in t:
        txt = open('data.b64').read().strip()
        return len(set(base64.b64decode(txt).split()))
    if 'maximum number of sessions' in t:
        cur=mx=0
        for l in open('events.log'):
            ev = l.split()[-1]
            cur += 1 if ev=='login' else -1
            mx = max(mx,cur)
        return mx
    if 'anagram groups' in t:
        g = defaultdict(int)
        for l in open('words.txt'):
            w=l.strip()
            if w: g[''.join(sorted(w))]+=1
        return sum(1 for k,v in g.items() if v>=2)
    if 'secret' in t:
        if os.path.exists('stage1.tar'): tarfile.open('stage1.tar').extractall('.')
        cnt=0
        for root,_,fs in os.walk('.'):
            for f in fs:
                if f.endswith('.txt'):
                    if 'SECRET' in open(os.path.join(root,f),errors='ignore').read(): cnt+=1
        return cnt
    if 'odd numbers' in t:
        tot=0
        for l in open('data.txt'):
            l=l.strip()
            if l:
                n=int(l)
                if n%2: tot+=n
        return tot
    if 'domain (host) that appears most' in t:
        c=Counter()
        for l in open('urls.txt'):
            u=l.strip()
            if '//' in u:
                h=u.split('//',1)[1]
                c[h.split('/')[0]]+=1
        return c.most_common(1)[0][0]
    if 'natural order' in t:
        fs=[f for f in os.listdir('files')]
        fs.sort(key=lambda s:int(''.join(ch for ch in s if ch.isdigit())))
        return fs[4]
    if 'connected components' in t:
        n=50; par=list(range(n))
        def find(x):
            while par[x]!=x: par[x]=par[par[x]]; x=par[x]
            return x
        for l in open('edges.txt'):
            p=l.split()
            a,b=int(p[0]),int(p[1])
            ra,rb=find(a),find(b)
            if ra!=rb: par[ra]=rb
        return len({find(i) for i in range(n)})
    if 'contiguous' in t:
        nums=[int(l) for l in open('nums.txt') if l.strip()]
        cnt=0; run=0
        # O(n^2) safe
        for i in range(len(nums)):
            s=0
            for j in range(i,len(nums)):
                s+=nums[j]
                if s>0: cnt+=1
        return cnt
    if 'record type' in t:
        c=Counter()
        for l in open('zone.txt'):
            p=l.split()
            if len(p)>=4: c[p[3]]+=1
        return c.most_common(1)[0][0]
    if 'roman numerals' in t:
        M={'I':1,'V':5,'X':10,'L':50,'C':100,'D':500,'M':1000}
        tot=0
        for l in open('romans.txt'):
            s=l.strip(); val=0; prev=0
            for ch in reversed(s):
                v=M[ch]
                val += -v if v<prev else v
                prev=max(prev,v)
            tot+=val
        return tot
    if 'duplicated' in t:
        c=Counter()
        for root,_,fs in os.walk('files'):
            for f in fs:
                if f.endswith('.txt'): c[open(os.path.join(root,f),errors='ignore').read()]+=1
        return sum(1 for v in c.values() if v>=2)
    if 'last field (bytes)' in t and 'post' in t:
        tot=0
        for l in open('access.log'):
            p=l.split()
            if len(p)>=2 and p[5].strip('"')=='POST': tot+=int(p[-1])
        return tot
    if 'distinct cat values' in t:
        with open('items.csv') as f:
            r=csv.DictReader(f)
            return len({row['cat'] for row in r})
    if 'total size in bytes' in t:
        tf=tarfile.open('archive.tar')
        return sum(m.size for m in tf.getmembers() if m.isfile())
    raise SystemExit('UNKNOWN TASK: '+t)

qs=json.load(open('/questions/questions_terminal.json'))
for q in qs:
    d=os.path.join(R,q['sandbox'])
    if os.path.exists(os.path.join(d,'out.txt')): continue
    ans=[]
    parts=sorted([p for p in os.listdir(d) if os.path.isfile(os.path.join(d,p,'task.md'))])
    if parts:
        for p in parts:
            pd=os.path.join(d,p)
            os.chdir(pd)
            ans.append(str(solve_text(open('task.md').read())))
            os.chdir(d)
    else:
        os.chdir(d)
        ans.append(str(solve_text(open('task.md').read())))
    out=','.join(ans)
    open(os.path.join(d,'out.txt'),'w').write(out+'\n')
    print(q['sandbox'], out)
print('done')
