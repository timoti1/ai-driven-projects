function parseFrames(rolls) {
  const frames = [];
  let i = 0;
  let frame = 1;
  const n = rolls.length;
  while (frame <= 10 && i < n) {
    if (frame < 10) {
      if (rolls[i] === 10) {
        frames.push([10]);
        i += 1;
      } else if (i + 1 >= n) {
        frames.push([rolls[i]]);
        i += 1;
      } else {
        if (rolls[i] + rolls[i + 1] > 10) return { frames, valid: false, complete: false };
        frames.push([rolls[i], rolls[i + 1]]);
        i += 2;
      }
    } else {
      const rest = rolls.slice(i);
      if (rest.length > 3) return { frames, valid: false, complete: true };
      if (rest.length === 1) return { frames: [...frames, rest], valid: true, complete: false };
      if (rest.length === 2) {
        if (rest[0] !== 10 && rest[0] + rest[1] > 10) {
          return { frames, valid: false, complete: false };
        }
        return {
          frames: [...frames, rest],
          valid: true,
          complete: rest[0] !== 10 && rest[0] + rest[1] !== 10,
        };
      }
      if (rest[0] === 10) {
        if (rest[1] !== 10 && rest[1] + rest[2] > 10) {
          return { frames, valid: false, complete: true };
        }
      } else if (rest[0] + rest[1] !== 10) {
        return { frames, valid: false, complete: true };
      }
      return { frames: [...frames, rest], valid: true, complete: true };
    }
    frame += 1;
  }
  return { frames, valid: true, complete: false };
}

export class Bowling {
  constructor() {
    this.rolls = [];
  }

  roll(pins) {
    if (pins < 0 || pins > 10) {
      throw new Error('Invalid roll: pins must be between 0 and 10');
    }
    const { complete } = parseFrames(this.rolls);
    if (complete) {
      throw new Error('Cannot roll after game is over');
    }
    const test = this.rolls.concat([pins]);
    const parsed = parseFrames(test);
    if (!parsed.valid) {
      throw new Error('Pin count exceeds pins on the wall');
    }
    this.rolls = test;
  }

  score() {
    const { valid, complete } = parseFrames(this.rolls);
    if (!valid) throw new Error('Pin count exceeds pins on the wall');
    if (!complete) throw new Error('Score cannot be taken until the end of the game');
    const rolls = this.rolls;
    let total = 0;
    let index = 0;
    for (let frame = 0; frame < 10; frame += 1) {
      if (rolls[index] === 10) {
        total += 10 + rolls[index + 1] + rolls[index + 2];
        index += 1;
      } else if (rolls[index] + rolls[index + 1] === 10) {
        total += 10 + rolls[index + 2];
        index += 2;
      } else {
        total += rolls[index] + rolls[index + 1];
        index += 2;
      }
    }
    return total;
  }
}
