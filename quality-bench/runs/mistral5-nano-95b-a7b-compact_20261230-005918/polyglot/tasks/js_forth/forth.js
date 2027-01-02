export class Forth {
  constructor() {
    this._stack = [];
    this.definitions = new Map();
  }

  evaluate(input) {
    const tokens = input.trim().split(/\s+/).filter(Boolean);
    const require = count => {
      if (this._stack.length < count) throw new Error('Insufficient number of items in stack');
    };
    const run = (wordTokens, expanding = new Set()) => {
      for (const token of wordTokens) {
        const upper = token.toUpperCase();
        if (/^[+-]?\d+$/.test(token)) {
          this._stack.push(Number(token));
        } else if (this.definitions.has(upper) && !expanding.has(upper)) {
          run(this.definitions.get(upper), new Set([...expanding, upper]));
        } else if (upper === '+') {
          require(2);
          const right = this._stack.pop();
          this._stack.push(this._stack.pop() + right);
        } else if (upper === '-') {
          require(2);
          const right = this._stack.pop();
          this._stack.push(this._stack.pop() - right);
        } else if (upper === '*') {
          require(2);
          const right = this._stack.pop();
          this._stack.push(this._stack.pop() * right);
        } else if (upper === '/') {
          require(2);
          const right = this._stack.pop();
          const left = this._stack.pop();
          if (right === 0) throw new Error('Divide by zero');
          const quotient = Math.trunc(left / right);
          this._stack.push(quotient);
        } else if (upper === 'DUP') {
          require(1);
          this._stack.push(this._stack.at(-1));
        } else if (upper === 'DROP') {
          require(1);
          this._stack.pop();
        } else if (upper === 'SWAP') {
          require(2);
          const top = this._stack.length - 1;
          [this._stack[top], this._stack[top - 1]] = [this._stack[top - 1], this._stack[top]];
        } else if (upper === 'OVER') {
          require(2);
          this._stack.push(this._stack.at(-2));
        } else throw new Error(`Undefined operation: ${token}`);
      }
    };

    let index = 0;
    while (index < tokens.length) {
      if (tokens[index] === ':') {
        index++;
        if (index >= tokens.length) throw new Error('Malformed definition');
        const name = tokens[index++].toUpperCase();
        const body = [];
        while (index < tokens.length && tokens[index] !== ';') body.push(tokens[index++]);
        if (index >= tokens.length) throw new Error('Malformed definition: missing ;');
        this.definitions.set(name, body);
      } else run([tokens[index]]);
      index++;
    }
    return this._stack;
  }

  get stack() {
    return [...this._stack];
  }
}
