export class Bowling {
  constructor() {
    this._rolls = [];
    this._frame = 0;
    this._firstPins = 0;
    this._ballInFrame = 0;
    this._done = false;
  }

  roll(pins) {
    if (pins < 0 || pins > 10) {
      throw new Error("invalid roll");
    }
    if (this._done) {
      throw new Error("game already finished");
    }
    this._rolls.push(pins);

    if (this._frame < 9) {
      if (this._ballInFrame === 0) {
        this._firstPins = pins;
        this._ballInFrame = 1;
        if (pins === 10) this._nextFrame();
      } else {
        if (this._firstPins + pins > 10) {
          throw new Error("invalid roll: more than ten pins in a frame");
        }
        this._nextFrame();
      }
    } else {
      if (this._ballInFrame === 0) {
        this._firstPins = pins;
        this._ballInFrame = 1;
      } else if (this._ballInFrame === 1) {
        if (this._firstPins === 10 || this._firstPins + pins === 10) {
          this._ballInFrame = 2;
        } else {
          this._done = true;
        }
      } else {
        this._done = true;
      }
    }
  }

  _nextFrame() {
    this._frame += 1;
    this._ballInFrame = 0;
    if (this._frame === 10) this._done = true;
  }

  score() {
    if (!this._done) {
      throw new Error("score cannot be taken until the end of the game");
    }
    const rolls = this._rolls;
    let score = 0;
    let i = 0;
    for (let frame = 0; frame < 10; frame++) {
      if (rolls[i] === 10) {
        score += 10 + rolls[i + 1] + rolls[i + 2];
        i += 1;
      } else {
        score += rolls[i] + rolls[i + 1];
        if (rolls[i] + rolls[i + 1] === 10) {
          score += rolls[i + 2];
        }
        i += 2;
      }
    }
    return score;
  }
}