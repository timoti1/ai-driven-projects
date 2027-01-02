export class Binary {
  constructor(binary) {
    this.errors = [];
    this.input = binary === undefined || binary === null ? '' : String(binary);
    if (this.input.length === 0) {
      this.errors.push('Input cannot be empty');
    } else if (/[^01]/.test(this.input)) {
      this.errors.push('Binary is only made up of 0s and 1s');
    }
  }

  toDecimal() {
    if (this.errors.length > 0) return 0;
    let decimal = 0;
    for (const char of this.input) {
      decimal = decimal * 2 + Number(char);
    }
    return decimal;
  }
}
