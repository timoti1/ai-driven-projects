const YEAR_IN_SECONDS = 31557600;

const PERIODS = {
  mercury: 0.2408467,
  venus: 0.61519726,
  earth: 1.0,
  mars: 1.8808158,
  jupiter: 11.862615,
  saturn: 29.447498,
  uranus: 84.016846,
  neptune: 164.79132,
};

export const age = (planet, seconds) => {
  let name = planet;
  let secondsOnEarth = seconds;
  if (typeof planet === 'number' && typeof seconds === 'string') {
    name = seconds;
    secondsOnEarth = planet;
  } else if (typeof planet === 'number') {
    name = 'earth';
    secondsOnEarth = planet;
  }
  const period = PERIODS[String(name).toLowerCase()];
  if (period === undefined) throw new Error(`Unknown planet: ${name}`);
  const years = Number(secondsOnEarth) / (YEAR_IN_SECONDS * period);
  return Math.round(years * 100) / 100;
};
