export class Bowling {
  constructor() {
    this.frames = [];
    this.rolls = [];
  }

  roll(pins) {
    if (!Number.isInteger(pins) || pins < 0 || pins > 10) throw new Error('invalid roll');
    let index = this.frames.length ? this.frames.length - 1 : 0;
    if (this.frames.length) {
      const last = this.frames[index];
      if (index < 9) {
        if (last[0] === 10 || last.length === 2) index++;
      } else if (last.length) {
        let complete;
        if (last[0] === 10) complete = last.length === 3;
        else if (last.length === 1) complete = false;
        else if (last.length === 2) complete = last[0] + last[1] !== 10;
        else complete = true;
        if (complete) throw new Error('game is complete');
      }
      if (index >= 10) throw new Error('game is complete');
    }
    while (this.frames.length <= index) this.frames.push([]);
    this.frames[index].push(pins);
    this.rolls.push(pins);
  }

  score() {
    if (this.frames.length !== 10) throw new Error('game is not complete');
    const tenth = this.frames[9];
    const complete = tenth[0] === 10 ? tenth.length === 3
      : tenth.length >= 2 && (tenth[0] + tenth[1] !== 10 || tenth.length === 3);
    if (!complete) throw new Error('game is not complete');
    let score = 0;
    let i = 0;
    for (let frame = 0; frame < 9; frame++) {
      if (this.rolls[i] === 10) {
        score += 10 + this.rolls[i + 1] + this.rolls[i + 2];
        i++;
      } else if (this.rolls[i] + this.rolls[i + 1] === 10) {
        score += 10 + this.rolls[i + 2];
        i += 2;
      } else {
        score += this.rolls[i] + this.rolls[i + 1];
        i += 2;
      }
    }
    return score + tenth.reduce((sum, pins) => sum + pins, 0);
  }
}
