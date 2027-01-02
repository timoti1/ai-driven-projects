export class Forth {
  constructor() {
    this._stack = [];
    this.words = new Map();
  }

  get stack() { return [...this._stack]; }

  evaluate(input) {
    const tokens = input.trim().split(/\s+/).filter(Boolean);
    const require = count => {
      if (this._stack.length < count) throw new Error('stack underflow');
    };
    const execute = words => {
      let i = 0;
      while (i < words.length) {
        const token = words[i];
        const upper = token.toUpperCase();
        if (upper === ':') {
          const end = words.indexOf(';', i + 1);
          if (end < 0 || end === i + 1 || end === i + 2) throw new Error('invalid definition');
          this.words.set(words[i + 1].toUpperCase(), words.slice(i + 2, end));
          i = end + 1;
          continue;
        }
        if (token === ';') throw new Error('unexpected ;');
        if (/^[+-]?\d+$/.test(token)) {
          this._stack.push(Number(token));
        } else if (this.words.has(upper)) {
          execute(this.words.get(upper));
        } else if (upper === '+' || upper === '-' || upper === '*' || upper === '/') {
          require(2);
          const right = this._stack.pop();
          const left = this._stack.pop();
          if (upper === '+') this._stack.push(left + right);
          if (upper === '-') this._stack.push(left - right);
          if (upper === '*') this._stack.push(left * right);
          if (upper === '/') {
            if (right === 0) throw new Error('divide by zero');
            this._stack.push(Math.trunc(left / right));
          }
        } else if (upper === 'DUP') {
          require(1); this._stack.push(this._stack[this._stack.length - 1]);
        } else if (upper === 'DROP') {
          require(1); this._stack.pop();
        } else if (upper === 'SWAP') {
          require(2); [this._stack[this._stack.length - 1], this._stack[this._stack.length - 2]] = [this._stack[this._stack.length - 2], this._stack[this._stack.length - 1]];
        } else if (upper === 'OVER') {
          require(2); this._stack.push(this._stack[this._stack.length - 2]);
        } else {
          throw new Error(`undefined operation: ${token}`);
        }
        i++;
      }
    };
    execute(tokens);
    return this.stack;
  }
}
