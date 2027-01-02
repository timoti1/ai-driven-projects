
from json import dumps
class Tree:
    def __init__(self, label, children=None):
        self.label=label; self.children=children if children is not None else []
    def __dict__(self): return {self.label: [c.__dict__() for c in sorted(self.children)]}
    def __str__(self, indent=None): return dumps(self.__dict__(), indent=indent)
    def __lt__(self, other): return self.label < other.label
    def __eq__(self, other): return self.__dict__()==other.__dict__()
    def _find(self, node, label, parent=None):
        if node.label==label: return (node, parent)
        for c in node.children:
            r=self._find(c, label, node)
            if r: return r
        return None
    def from_pov(self, from_node):
        found=self._find(self, from_node)
        if not found: raise ValueError("Node not found")
        node, parent = found
        # Build adjacency parent map via traversal
        parent_map={}
        def walk(n,p):
            parent_map[n.label]=p
            for c in n.children: walk(c,n)
        walk(self, None)
        # Rebuild: make new tree rooted at from_node using undirected adjacency
        adj={}
        def build_adj(n):
            adj.setdefault(n.label, [])
            for c in n.children:
                adj[n.label].append(c.label); adj.setdefault(c.label, []).append(n.label)
                build_adj(c)
        build_adj(self)
        # BFS tree from root
        def make(label, visited):
            visited.add(label)
            children=[]
            for nb in sorted(adj[label], key=lambda x: str(x)):
                if nb not in visited:
                    children.append(make(nb, visited))
            return Tree(label, children)
        return make(from_node, set())
    def path_to(self, from_node, to_node):
        # Use from_pov then DFS? Simpler: find undirected path
        adj={}
        def build_adj(n):
            adj.setdefault(n.label, [])
            for c in n.children:
                adj[n.label].append(c.label); adj.setdefault(c.label, []).append(n.label); build_adj(c)
        build_adj(self)
        if from_node not in adj or to_node not in adj: raise ValueError("No path found")
        # BFS
        from collections import deque
        q=deque([from_node]); parent={from_node:None}
        while q:
            cur=q.popleft()
            if cur==to_node: break
            for nb in adj[cur]:
                if nb not in parent: parent[nb]=cur; q.append(nb)
        if to_node not in parent: raise ValueError("No path found")
        path=[]; cur=to_node
        while cur is not None: path.append(cur); cur=parent[cur]
        return list(reversed(path))
