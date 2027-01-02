from json import dumps
class Tree:
    def __init__(self, label, children=None):
        self.label = label; self.children = children if children is not None else []
    def __dict__(self):
        return {self.label: [c.__dict__() for c in sorted(self.children)]}
    def __str__(self, indent=None): return dumps(self.__dict__(), indent=indent)
    def __lt__(self, other): return self.label < other.label
    def __eq__(self, other): return self.__dict__() == other.__dict__()
    def _find(self, node, target):
        if node.label==target: return node
        for c in node.children:
            r=self._find(c,target)
            if r: return r
        return None
    def from_pov(self, from_node):
        node=self._find(self, from_node)
        if not node: raise ValueError("not found")
        # path from root to node
        def path(n, target, acc):
            if n.label==target: return acc+[n]
            for c in n.children:
                r=path(c,target,acc+[n])
                if r: return r
            return None
        p=path(self, from_node, [])
        # root of pov is node, children are its children plus siblings? Actually pov tree: node as root, its children, and parent becomes child? Known Exercism: from_pov returns tree rooted at node, with parent as child and siblings? Let's implement: new root node, children = node.children + [parent_pov] where parent_pov excludes node from its children and includes grandparent etc recursively, plus siblings?
        # Simpler known algorithm: build by transforming: if node is root, return self
        # Build recursively function transform(current, parent_tree)
        def make(n, parent):
            # children: original children plus parent (if exists) as last child, where parent's children exclude n and include its own parent
            kids=[make(c, n) for c in n.children]
            if parent is not None:
                kids.append(make_parent(parent, n))
            return Tree(n.label, kids)
        def make_parent(n, exclude):
            # n is parent, exclude child
            kids=[make(c, n) for c in n.children if c is not exclude]
            # parent of n will be handled when make(n) called? Need avoid infinite: make_parent should include grandparent as child via make_parent chain
            # Instead construct via recursion on path:
            return Tree(n.label, kids)
        # Use path-based construction:
        def build(idx):
            node=p[idx]
            kids=[]
            if idx < len(p)-1:
                kids.append(build(idx+1))
            # siblings of node (children of parent excluding node)
            if idx>0:
                parent=p[idx-1]
                for sib in parent.children:
                    if sib is not node:
                        kids.append(Tree(sib.label, [Tree(c.label, []) for c in sib.children]))  # shallow? need deep copy of sibling subtrees
            return Tree(node.label, kids)
        # Actually build from root down gives root as original root, not pov. Need root = target node, its children = original children + parent structure
        def build_from_target(node, parent_node, grandparent):
            pass
        # Implement standard: root target, children = original children (deep), plus one child representing parent with its other children and its parent, etc.
        def deep_copy(n):
            return Tree(n.label, [deep_copy(c) for c in n.children])
        def parent_tree(idx):
            # tree for p[idx] excluding child p[idx+1], with its parent chain
            node=p[idx]
            kids=[deep_copy(c) for c in node.children if c is not p[idx+1]]
            if idx>0:
                kids.append(parent_tree(idx-1))
            return Tree(node.label, kids)
        kids=[deep_copy(c) for c in node.children]
        if len(p)>1:
            kids.append(parent_tree(len(p)-2))
        return Tree(node.label, kids)
    def path_to(self, from_node, to_node):
        def find_path(n, target, acc):
            if n.label==target: return acc+[n.label]
            for c in n.children:
                r=find_path(c,target,acc+[n.label])
                if r: return r
            return None
        p1=find_path(self, from_node, [])
        p2=find_path(self, to_node, [])
        if not p1 or not p2: raise ValueError("not found")
        # common prefix
        i=0
        while i<len(p1) and i<len(p2) and p1[i]==p2[i]: i+=1
        # go up from from_node to common ancestor (exclusive of common? include steps)
        up=list(reversed(p1[i-1:])) if i>0 else []
        # Actually path should be: nodes from from_node up to common ancestor, then down to to_node excluding common ancestor duplicate?
        # Known example: path from root child etc. Use: up = reversed(p1[i-1:])? Test later.
        # Simpler: result = list(reversed(p1[i:])) + p2[i:]  ??? Let's think: p1 = [root, A, B], p2=[root, A, C], common i=2 (root,A). Path B -> A -> C : reversed(p1[i:]) = [B], + p2[i:] = [C] but missing A.
        result = list(reversed(p1[i:])) + p2[i:]
        # include common node if both have it and result doesn't start with it? Above gives B,C missing A. So insert common ancestor between:
        if i>0:
            result = list(reversed(p1[i:])) + [p1[i-1]] + p2[i:]
        else:
            result = list(reversed(p1)) + p2
        return result
