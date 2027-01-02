export class Forth {
  constructor() {
    this._stack = [];
    this.words = {};
  }

  get stack() {
    return this._stack.slice();
  }

  evaluate(input) {
    const tokens = String(input).split(/\s+/).filter((token) => token !== '');
    let index = 0;
    while (index < tokens.length) {
      const token = tokens[index];
      if (token === ':') {
        if (index + 1 >= tokens.length) throw new Error('missing definition name');
        const name = tokens[index + 1];
        if (/^-?\d+$/.test(name)) throw new Error('illegal operation');
        const body = [];
        let j = index + 2;
        while (j < tokens.length && tokens[j] !== ';') {
          body.push(tokens[j]);
          j += 1;
        }
        if (j >= tokens.length) throw new Error('definition missing semicolon');
        if (body.length === 0) throw new Error('empty definition');
        const expanded = [];
        for (const word of body) {
          if (this.words[word] !== undefined) expanded.push(...this.words[word]);
          else expanded.push(word);
        }
        this.words[name] = expanded;
        index = j + 1;
        continue;
      }
      this._execute(token.toLowerCase());
      index += 1;
    }
  }

  _isNumber(token) {
    return /^-?\d+$/.test(token);
  }

  _execute(token) {
    if (this.words[token] !== undefined) {
      for (const word of this.words[token]) this._execute(word);
      return;
    }
    if (['+', '-', '*', '/'].includes(token)) return this._operator(token);
    if (['dup', 'drop', 'swap', 'over'].includes(token)) return this._stackOp(token);
    if (this._isNumber(token)) {
      this._stack.push(parseInt(token, 10));
      return;
    }
    throw new Error('unknown word');
  }

  _need(count) {
    if (this._stack.length < count) {
      throw new Error('Insufficient operands');
    }
  }

  _operator(op) {
    this._need(2);
    const b = this._stack.pop();
    const a = this._stack.pop();
    if (op === '+') this._stack.push(a + b);
    else if (op === '-') this._stack.push(a - b);
    else if (op === '*') this._stack.push(a * b);
    else {
      if (b === 0) throw new Error('divide by zero');
      this._stack.push(Math.trunc(a / b));
    }
  }

  _stackOp(op) {
    if (op === 'dup') {
      this._need(1);
      this._stack.push(this._stack[this._stack.length - 1]);
    } else if (op === 'drop') {
      this._need(1);
      this._stack.pop();
    } else if (op === 'swap') {
      this._need(2);
      const a = this._stack.pop();
      const b = this._stack.pop();
      this._stack.push(a);
      this._stack.push(b);
    } else if (op === 'over') {
      this._need(2);
      this._stack.push(this._stack[this._stack.length - 2]);
    }
  }
}
