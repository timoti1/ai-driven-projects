
class Zipper:
    def __init__(self, tree, path=None):
        self._tree=tree; self._path=path or []
    @staticmethod
    def from_tree(tree): return Zipper(tree, [])
    def _node_at(self, path):
        n=self._tree
        for d in path: n=n[d]
        return n
    def value(self): return self._node_at(self._path)[0]
    def set_value(self, v):
        import copy
        t=copy.deepcopy(self._tree); node=self._node_at_path(t, self._path); node[0]=v
        return Zipper(t, self._path)
    def _node_at_path(self, tree, path):
        n=tree
        for d in path: n=n[d]
        return n
    def left(self):
        if self._path and self._path[-1]==1: return Zipper(self._tree, self._path[:-1]+[0])
        return None
    def set_left(self, v):
        import copy; t=copy.deepcopy(self._tree)
        if self._path: parent=self._node_at_path(t, self._path[:-1]); parent[self._path[-1]]=v
        return Zipper(t, self._path)
    def right(self):
        if self._path and self._path[-1]==0: return Zipper(self._tree, self._path[:-1]+[1])
        return None
    def set_right(self, v):
        import copy; t=copy.deepcopy(self._tree)
        if self._path: parent=self._node_at_path(t, self._path[:-1]); parent[self._path[-1]]=v
        return Zipper(t, self._path)
    def up(self):
        if not self._path: return None
        return Zipper(self._tree, self._path[:-1])
    def to_tree(self): return self._tree
