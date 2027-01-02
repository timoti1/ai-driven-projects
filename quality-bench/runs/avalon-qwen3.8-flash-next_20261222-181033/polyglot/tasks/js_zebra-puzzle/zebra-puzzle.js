const NATIONALITIES = ['Englishman', 'Spaniard', 'Ukrainian', 'Norwegian', 'Japanese'];
const COLORS = ['red', 'green', 'ivory', 'yellow', 'blue'];
const PETS = ['dog', 'snails', 'fox', 'horse', 'zebra'];
const DRINKS = ['coffee', 'tea', 'milk', 'orange juice', 'water'];
const SMOKES = ['Old Gold', 'Kools', 'Chesterfields', 'Lucky Strike', 'Parliaments'];

function permutations(items) {
  if (items.length <= 1) return [items.slice()];
  const result = [];
  for (let index = 0; index < items.length; index += 1) {
    const rest = items.slice(0, index).concat(items.slice(index + 1));
    for (const tail of permutations(rest)) result.push([items[index], ...tail]);
  }
  return result;
}

function adjacent(a, b) {
  return Math.abs(a - b) === 1;
}

function solve() {
  for (const nationality of permutations(NATIONALITIES)) {
    if (nationality[0] !== 'Norwegian') continue;
    for (const color of permutations(COLORS)) {
      if (color.indexOf('green') !== color.indexOf('ivory') + 1) continue;
      if (color.indexOf('red') !== nationality.indexOf('Englishman')) continue;
      if (!adjacent(0, color.indexOf('blue'))) continue;
      for (const drink of permutations(DRINKS)) {
        if (drink[2] !== 'milk') continue;
        if (drink.indexOf('coffee') !== color.indexOf('green')) continue;
        if (drink.indexOf('tea') !== nationality.indexOf('Ukrainian')) continue;
        for (const smoke of permutations(SMOKES)) {
          if (smoke.indexOf('Kools') !== color.indexOf('yellow')) continue;
          if (smoke.indexOf('Parliaments') !== nationality.indexOf('Japanese')) continue;
          if (smoke.indexOf('Lucky Strike') !== drink.indexOf('orange juice')) continue;
          for (const pet of permutations(PETS)) {
            if (pet.indexOf('snails') !== nationality.indexOf('Spaniard')) continue;
            if (pet.indexOf('dog') !== nationality.indexOf('Englishman')) continue;
            if (!adjacent(pet.indexOf('fox'), smoke.indexOf('Chesterfields'))) continue;
            if (!adjacent(pet.indexOf('horse'), smoke.indexOf('Kools'))) continue;
            return { nationality, color, pet, drink, smoke };
          }
        }
      }
    }
  }
  return null;
}

export class ZebraPuzzle {
  constructor() {
    this.solution = solve();
  }

  waterDrinker() {
    const house = this.solution.drink.indexOf('water');
    return this.solution.nationality[house];
  }

  zebraOwner() {
    const house = this.solution.pet.indexOf('zebra');
    return this.solution.nationality[house];
  }
}
