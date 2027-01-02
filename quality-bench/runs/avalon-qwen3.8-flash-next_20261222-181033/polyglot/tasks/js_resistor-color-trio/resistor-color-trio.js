const COLORS = [
  'black',
  'brown',
  'red',
  'orange',
  'yellow',
  'green',
  'blue',
  'violet',
  'grey',
  'white',
];

export class ResistorColorTrio {
  constructor(colors) {
    this.colors = colors;
  }

  label() {
    const [tens, ones, zeros] = this.colors.map((color) => COLORS.indexOf(color));
    const value = (tens * 10 + ones) * 10 ** zeros;
    if (value >= 1000) {
      const kilo = value / 1000;
      return { label: `${kilo} kiloohms`, ohms: value };
    }
    return { label: `${value} ohms`, ohms: value };
  }
}
