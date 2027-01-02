export class Binary {
  constructor(binary) {
    this.binary = binary;
  }

  toDecimal() {
    if (typeof this.binary !== 'string' || this.binary.length === 0 || !/^[01]+$/.test(this.binary)) {
      throw new Error('invalid binary input');
    }
    let decimal = 0;
    for (const digit of this.binary) decimal = decimal * 2 + Number(digit);
    return decimal;
  }
}
