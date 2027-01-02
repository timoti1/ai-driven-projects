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
    ordered = sorted(records, key=lambda record: record.record_id)
    ids = [record.record_id for record in ordered]
    if ids != list(range(len(ordered))):
        raise ValueError("broken tree: record IDs must be unique and contiguous")
    nodes = {record.record_id: Node(record.record_id) for record in ordered}
    for record in ordered:
        if record.record_id == 0:
            if record.parent_id != 0:
                raise ValueError("invalid root record")
            continue
        if record.parent_id >= record.record_id or record.parent_id not in nodes:
            raise ValueError("invalid parent record")
        nodes[record.parent_id].children.append(nodes[record.record_id])
    return nodes[0]
