const values = {
  black: 0, brown: 1, red: 2, orange: 3, yellow: 4,
  green: 5, blue: 6, violet: 7, grey: 8, white: 9,
};

export class ResistorColorTrio {
  constructor(...colors) {
    this.colors = colors.length === 1 && Array.isArray(colors[0]) ? [...colors[0]] : colors;
    if (this.colors.length !== 3 || this.colors.some(color => !(color in values))) {
      throw new Error('Exactly three valid colors are required');
    }
  }

  label() {
    const [first, second, third] = this.colors.map(color => values[color]);
    const resistance = (first * 10 + second) * 10 ** third;
    let divisor = 1;
    let unit = 'ohms';
    if (resistance >= 1_000_000_000) {
      divisor = 1_000_000_000;
      unit = 'gigaohms';
    } else if (resistance >= 1_000_000) {
      divisor = 1_000_000;
      unit = 'megaohms';
    } else if (resistance >= 1_000) {
      divisor = 1_000;
      unit = 'kiloohms';
    }
    return `${resistance / divisor} ${unit}`;
  }
}
