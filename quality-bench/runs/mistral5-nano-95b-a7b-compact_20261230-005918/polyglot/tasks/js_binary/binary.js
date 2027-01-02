export class Binary {
  constructor(binary) {
    if (typeof binary !== 'string' || !/^[01]+$/.test(binary)) {
      throw new Error('Invalid binary number');
    }
    this.binary = binary;
  }

  toDecimal() {
    let decimal = 0;
    for (const digit of this.binary) decimal = decimal * 2 + Number(digit);
    return decimal;
  }
}
