class Record:
    def __init__(self, record_id, parent_id):
        self.record_id = record_id; self.parent_id = parent_id
class Node:
    def __init__(self, node_id):
        self.node_id = node_id; self.children = []
def BuildTree(records):
    if not records: return None
    ids=sorted(r.record_id for r in records)
    if ids!=list(range(len(records))): raise ValueError("broken tree")
    for r in records:
        if r.record_id==0 and r.parent_id!=0: raise ValueError("root parent")
        if r.record_id<r.parent_id: raise ValueError("parent")
        if r.record_id==r.parent_id and r.record_id!=0: raise ValueError("self parent")
    nodes={i:Node(i) for i in ids}
    for r in records:
        if r.record_id!=0: nodes[r.parent_id].children.append(nodes[r.record_id])
    for n in nodes.values(): n.children.sort(key=lambda x:x.node_id)
    return nodes[0]
