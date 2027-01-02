class Record:
    def __init__(self, record_id, parent_id):
        self.record_id = record_id
        self.parent_id = parent_id


class Node:
    def __init__(self, node_id):
        self.node_id = node_id
        self.children = []

    def __eq__(self, other):
        return self.__dict__() == other.__dict__()

    def __dict__(self):
        return {
            "node_id": self.node_id,
            "children": [child.__dict__() for child in self.children],
        }

    def __repr__(self):
        return f"Node({self.node_id}, {self.children!r})"


def BuildTree(records):
    if not records:
        return None

    ordered = sorted(records, key=lambda record: record.record_id)
    ids = [record.record_id for record in ordered]

    if ids[0] != 0 or ids[-1] != len(ids) - 1 or len(set(ids)) != len(ids):
        raise ValueError("Number of records does not match IDs")

    nodes = {record.record_id: Node(record.record_id) for record in ordered}

    for record in ordered:
        if record.record_id == record.parent_id:
            if record.record_id != 0:
                raise ValueError("Root is its own parent")
        elif record.parent_id > record.record_id:
            raise ValueError("Child must have a smaller id than its parent")
        elif record.parent_id not in nodes:
            raise ValueError("Parent not found")

    root = nodes[0]
    for record in ordered:
        if record.record_id == record.parent_id:
            continue
        nodes[record.parent_id].children.append(nodes[record.record_id])

    for node in nodes.values():
        node.children.sort(key=lambda child: child.node_id)

    return root
