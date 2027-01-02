class Crumb {
  constructor(value, side, other, up) {
    this.value = value;
    this.side = side;
    this.other = other;
    this.up = up;
  }
}

export class Zipper {
  constructor(node, trail = null) {
    this.node = node;
    this.trail = trail;
  }

  static fromTree(tree) {
    return new Zipper(tree, null);
  }

  toTree() {
    let current = this;
    for (;;) {
      const parent = current.up();
      if (parent === null) return current.node;
      current = parent;
    }
  }

  value() {
    return this.node.value;
  }

  left() {
    if (!this.node || this.node.left === null || this.node.left === undefined) return null;
    return new Zipper(
      this.node.left,
      new Crumb(this.node.value, 'left', this.node.right || null, this.trail),
    );
  }

  right() {
    if (!this.node || this.node.right === null || this.node.right === undefined) return null;
    return new Zipper(
      this.node.right,
      new Crumb(this.node.value, 'right', this.node.left || null, this.trail),
    );
  }

  up() {
    if (this.trail === null) return null;
    const crumb = this.trail;
    const node = {
      value: crumb.value,
      left: crumb.side === 'left' ? this.node : crumb.other,
      right: crumb.side === 'right' ? this.node : crumb.other,
    };
    return new Zipper(node, crumb.up);
  }

  setValue(value) {
    return new Zipper({ ...this.node, value }, this.trail);
  }

  setLeft(tree) {
    return new Zipper({ ...this.node, left: tree === undefined ? null : tree }, this.trail);
  }

  setRight(tree) {
    return new Zipper({ ...this.node, right: tree === undefined ? null : tree }, this.trail);
  }
}
