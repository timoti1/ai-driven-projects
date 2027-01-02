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
    if len({record.record_id for record in records}) != len(records):
        raise ValueError("invalid tree: duplicate record id")
    ordered = sorted(records, key=lambda record: record.record_id)
    if [record.record_id for record in ordered] != list(range(len(records))):
        raise ValueError("broken tree: ids must be contiguous")
    by_id = {record.record_id: record for record in ordered}
    root_record = by_id[0]
    if root_record.parent_id != 0:
        raise ValueError("invalid root")
    for record in ordered[1:]:
        if not 0 <= record.parent_id < record.record_id:
            raise ValueError("invalid parent id")
    nodes = {record.record_id: Node(record.record_id) for record in ordered}
    for record in ordered[1:]:
        nodes[record.parent_id].children.append(nodes[record.record_id])
    return nodes[0]
