
class Record:
    def __init__(self, record_id, parent_id):
        self.record_id=record_id; self.parent_id=parent_id
class Node:
    def __init__(self, node_id):
        self.node_id=node_id; self.children=[]
def BuildTree(records):
    if not records: return None
    ids=sorted(r.record_id for r in records)
    if ids!=list(range(len(records))): raise ValueError("broken tree")
    nodes={r.record_id: Node(r.record_id) for r in records}
    root=None
    for r in records:
        if r.parent_id==r.record_id:
            if r.record_id!=0: raise ValueError("invalid")
            root=nodes[0]
        elif r.parent_id>r.record_id: raise ValueError("invalid")
        else:
            if r.parent_id not in nodes: raise ValueError("invalid")
            nodes[r.parent_id].children.append(nodes[r.record_id])
    return root
