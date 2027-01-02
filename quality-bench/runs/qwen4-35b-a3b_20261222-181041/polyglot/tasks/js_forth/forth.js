export class Forth {
  constructor() {
    this._stack = [];
    this._defines = {};
  }

  get stack() {
    return [...this._stack];
  }

  evaluate(input) {
    const tokens = String(input).split(/\s+/).filter((t) => t !== "");
    let i = 0;
    while (i < tokens.length) {
      const tok = tokens[i];
      if (tok === ":" ) {
        const name = tokens[i + 1].toLowerCase();
        i += 2;
        const body = [];
        while (i < tokens.length && tokens[i].toLowerCase() !== ";") {
          body.push(tokens[i]);
          i++;
        }
        if (i >= tokens.length) throw new Error("undefined operation");
        this._defines[name] = body;
        i++;
        continue;
      }
      this._run([tok]);
      i++;
    }
    return this.stack;
  }

  _run(words) {
    for (const tok of words) {
      const tl = tok.toLowerCase();
      if (/^-?\d+$/.test(tok)) {
        this._stack.push(parseInt(tok, 10));
      } else if (tl === "+") {
        this._binop((a, b) => a + b);
      } else if (tl === "-") {
        this._binop((a, b) => a - b);
      } else if (tl === "*") {
        this._binop((a, b) => a * b);
      } else if (tl === "/") {
        this._binop((a, b) => {
          if (b === 0) throw new Error("divide by zero");
          const q = Math.abs(a) / Math.abs(b);
          const sign = (a >= 0) === (b >= 0) ? 1 : -1;
          return sign * Math.floor(q);
        });
      } else if (tl === "dup") {
        this._underflow(1);
        this._stack.push(this._stack[this._stack.length - 1]);
      } else if (tl === "drop") {
        this._underflow(1);
        this._stack.pop();
      } else if (tl === "swap") {
        this._underflow(2);
        const tmp = this._stack[this._stack.length - 1];
        this._stack[this._stack.length - 1] = this._stack[this._stack.length - 2];
        this._stack[this._stack.length - 2] = tmp;
      } else if (tl === "over") {
        this._underflow(2);
        this._stack.push(this._stack[this._stack.length - 2]);
      } else if (tl in this._defines) {
        this._run(this._defines[tl]);
      } else {
        throw new Error("undefined operation");
      }
    }
  }

  _underflow(n) {
    if (this._stack.length < n) throw new Error("stack underflow");
  }

  _binop(op) {
    this._underflow(2);
    const b = this._stack.pop();
    const a = this._stack.pop();
    this._stack.push(op(a, b));
  }
}