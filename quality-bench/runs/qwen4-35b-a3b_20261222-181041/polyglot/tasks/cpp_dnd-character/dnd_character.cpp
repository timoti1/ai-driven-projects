#include "dnd_character.h"

#include <algorithm>
#include <cmath>
#include <cstdlib>

namespace dnd_character {

int Character::roll_dice() {
  return 1 + std::rand() % 6;
}

int Character::ability_score() {
  int rolls[4];
  for (int i = 0; i < 4; i++) rolls[i] = roll_dice();
  std::sort(rolls, rolls + 4);
  return rolls[1] + rolls[2] + rolls[3];
}

Character::Character()
    : strength(ability_score()),
      dexterity(ability_score()),
      constitution(ability_score()),
      intelligence(ability_score()),
      wisdom(ability_score()),
      charisma(ability_score()) {
  hitpoints = 10 + modifier(constitution);
}

int Character::modifier(int ability) const {
  return static_cast<int>(std::floor((ability - 10) / 2.0));
}

}  // namespace dnd_character