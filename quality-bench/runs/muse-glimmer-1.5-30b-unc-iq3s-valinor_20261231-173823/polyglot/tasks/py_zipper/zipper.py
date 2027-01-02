class Zipper:
    def __init__(self, tree, trail=None):
        self.tree=tree; self.trail=trail or []  # trail list of (node, index)
    @staticmethod
    def from_tree(tree):
        return Zipper(tree, [])
    def value(self): return self.tree[0]
    def set_value(self, v):
        new=[v]+self.tree[1:]; return self._rebuild(new)
    def left(self):
        if self.tree[1] is None: return None
        return Zipper(self.tree[1], self.trail+[(self.tree, 1)])
    def right(self):
        if self.tree[2] is None: return None
        return Zipper(self.tree[2], self.trail+[(self.tree, 2)])
    def up(self):
        if not self.trail: return None
        parent, idx = self.trail[-1]
        return Zipper(parent, self.trail[:-1])
    def set_left(self, left):
        new=[self.tree[0], left, self.tree[2]]; return self._rebuild(new)
    def set_right(self, right):
        new=[self.tree[0], self.tree[1], right]; return self._rebuild(new)
    def _rebuild(self, new):
        if not self.trail: return Zipper(new, [])
        parent, idx = self.trail[-1]
        new_parent=[parent[0], new if idx==1 else parent[1], new if idx==2 else parent[2]]
        return Zipper(new_parent, self.trail[:-1])._rebuild_up(new_parent) if False else Zipper(new_parent, self.trail[:-1])
        # This only rebuilds one level - need full rebuild via up chain; caller expects root? Actually set_* should return zipper at same focus with updated tree propagated to root? In Exercism, set_value returns zipper whose to_tree reflects change. Our one-level rebuild returns parent as focus, wrong.
    def to_tree(self):
        # need propagate up: reconstruct from trail
        cur=self.tree
        for parent, idx in reversed(self.trail):
            cur=[parent[0], cur if idx==1 else parent[1], cur if idx==2 else parent[2]]
        return cur
