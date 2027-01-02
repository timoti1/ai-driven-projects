//
// This is only a SKELETON file for the 'Space Age' exercise. It's been provided as a
// convenience to get you started writing code faster.
//

const EARTH_YEAR_SECONDS = 31557600;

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

export const age = (...args) => {
  let planet, seconds;
  if (typeof args[0] === 'number') {
    seconds = args[0];
    planet = args[1];
  } else {
    planet = args[0];
    seconds = args[1];
  }
  const period = PERIODS[String(planet).toLowerCase()];
  if (period === undefined) {
    throw new Error(`Unknown planet: ${planet}`);
  }
  return seconds / (EARTH_YEAR_SECONDS * period);
};