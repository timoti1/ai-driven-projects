class Record:
    def __init__(self, record_id, parent_id):
        self.record_id = record_id
        self.parent_id = parent_id


class Node:
    def __init__(self, node_id):
        self.node_id = node_id
        self.children = []


def BuildTree(records):
    if not records:
        return None

    records = sorted(records, key=lambda r: r.record_id)
    ids = [r.record_id for r in records]
    if ids[0] != 0:
        raise ValueError("invalid")
    if ids[-1] != len(ids) - 1:
        raise ValueError("broken tree")

    nodes = {r.record_id: Node(r.record_id) for r in records}
    for r in records:
        if r.record_id == 0:
            if r.parent_id != 0:
                raise ValueError("error!")
            continue
        if r.record_id < r.parent_id:
            raise ValueError("something went wrong!")
        if r.record_id == r.parent_id:
            raise ValueError("error!")
        nodes[r.parent_id].children.append(nodes[r.record_id])

    return nodes[0]