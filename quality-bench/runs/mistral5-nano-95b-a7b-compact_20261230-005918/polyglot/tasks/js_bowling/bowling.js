export class Bowling {
  constructor() {
    this.rolls = [];
  }

  roll(pins) {
    if (!Number.isInteger(pins) || pins < 0 || pins > 10) {
      throw new Error('Invalid ball throw: pins must be between 0 and 10');
    }
    const index = this.rolls.length;
    let position = 0;
    for (let frame = 0; frame < 9 && position < this.rolls.length; frame++) {
      position += this.rolls[position] === 10 ? 1 : Math.min(2, this.rolls.length - position);
    }
    const inTenth = index - position;
    if (inTenth >= 3) throw new Error('Game is already over');
    if (inTenth === 2) {
      const first = this.rolls[position];
      const second = this.rolls[position + 1];
      if (first !== 10 && first + second !== 10) {
        throw new Error('Cannot throw bonus with an open tenth frame');
      }
    }
    this.rolls.push(pins);
  }

  score() {
    const rolls = this.rolls;
    let index = 0;
    let total = 0;
    for (let frame = 0; frame < 9; frame++) {
      if (index >= rolls.length) throw new Error('Game not complete');
      if (rolls[index] === 10) {
        if (index + 2 >= rolls.length) throw new Error('Game not complete');
        total += 10 + rolls[index + 1] + rolls[index + 2];
        index += 1;
      } else {
        if (index + 1 >= rolls.length) throw new Error('Game not complete');
        if (rolls[index] + rolls[index + 1] === 10) {
          if (index + 2 >= rolls.length) throw new Error('Game not complete');
          total += 10 + rolls[index + 2];
        } else total += rolls[index] + rolls[index + 1];
        index += 2;
      }
    }
    const remaining = rolls.slice(index);
    if (remaining.length < 2 || remaining.length > 3) throw new Error('Game not complete');
    if (remaining[0] === 10 && remaining.length < 3) throw new Error('Game not complete');
    return total + remaining.reduce((sum, pins) => sum + pins, 0);
  }
}
