export class ResistorColorTrio {
  constructor(...colors) {
    this.colors = colors.length === 1 && Array.isArray(colors[0]) ? colors[0] : colors;
  }

  label() {
    const values = { black: 0, brown: 1, red: 2, orange: 3, yellow: 4, green: 5, blue: 6, violet: 7, grey: 8, white: 9 };
    const [first, second, third] = this.colors;
    if (!(first in values) || !(second in values) || !(third in values)) throw new Error('invalid color');
    const resistance = (values[first] * 10 + values[second]) * 10 ** values[third];
    const prefixes = ['ohms', 'kiloohms', 'megaohms', 'gigaohms'];
    const exponent = Math.floor(Math.log10(resistance) / 3);
    const prefix = prefixes[Math.min(exponent, prefixes.length - 1)];
    const scaled = resistance / 10 ** (exponent * 3);
    return `${scaled} ${prefix}`;
  }
}
