//
// This is only a SKELETON file for the 'Zipper' exercise. It's been provided as a
// convenience to get you started writing code faster.
//

export class Zipper {
  constructor(tree = null, path = []) {
    this._tree = tree;
    this._path = path;
  }

  static fromTree(tree) {
    return new Zipper(tree, []);
  }

  _focus() {
    let node = this._tree;
    for (const dir of this._path) {
      node = node[dir];
    }
    return node;
  }

  _withPath(path) {
    return new Zipper(this._tree, path);
  }

  toTree() {
    return this._tree;
  }

  value() {
    const node = this._focus();
    return node === null ? null : node.value;
  }

  left() {
    const node = this._focus();
    if (node === null || node.left === undefined || node.left === null) {
      return null;
    }
    return this._withPath([...this._path, 'left']);
  }

  right() {
    const node = this._focus();
    if (node === null || node.right === undefined || node.right === null) {
      return null;
    }
    return this._withPath([...this._path, 'right']);
  }

  up() {
    if (this._path.length === 0) {
      return null;
    }
    return this._withPath(this._path.slice(0, -1));
  }

  setValue(value) {
    if (this._path.length === 0) {
      return new Zipper({ ...this._tree, value }, this._path);
    }
    const tree = structuredClone(this._tree);
    let node = tree;
    for (const dir of this._path) {
      node = node[dir];
    }
    node.value = value;
    return new Zipper(tree, this._path);
  }

  setLeft(leftTree) {
    if (this._path.length === 0) {
      return new Zipper({ ...this._tree, left: leftTree }, this._path);
    }
    const tree = structuredClone(this._tree);
    let node = tree;
    for (const dir of this._path) {
      node = node[dir];
    }
    node.left = leftTree;
    return new Zipper(tree, this._path);
  }

  setRight(rightTree) {
    if (this._path.length === 0) {
      return new Zipper({ ...this._tree, right: rightTree }, this._path);
    }
    const tree = structuredClone(this._tree);
    let node = tree;
    for (const dir of this._path) {
      node = node[dir];
    }
    node.right = rightTree;
    return new Zipper(tree, this._path);
  }
}