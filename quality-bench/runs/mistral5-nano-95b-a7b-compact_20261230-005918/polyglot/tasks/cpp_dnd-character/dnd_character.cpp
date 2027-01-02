#include "dnd_character.h"

#include <algorithm>
#include <cmath>
#include <cstdlib>

namespace dnd_character {

int roll() {
  int dice[4];
  for (int& die : dice) die = std::rand() % 6 + 1;
  std::sort(dice, dice + 4);
  return dice[1] + dice[2] + dice[3];
}

Character::Character()
    : strength_(roll()), dexterity_(roll()), constitution_(roll()),
      intelligence_(roll()), wisdom_(roll()), charisma_(roll()) {}

Character::Character(int strength, int dexterity, int constitution, int intelligence, int wisdom, int charisma)
    : strength_(strength), dexterity_(dexterity), constitution_(constitution),
      intelligence_(intelligence), wisdom_(wisdom), charisma_(charisma) {}

int Character::strength() const { return strength_; }
int Character::dexterity() const { return dexterity_; }
int Character::constitution() const { return constitution_; }
int Character::intelligence() const { return intelligence_; }
int Character::wisdom() const { return wisdom_; }
int Character::charisma() const { return charisma_; }
int Character::hitpoints() const {
  return 10 + static_cast<int>(std::floor((constitution_ - 10) / 2.0));
}

Character make_character() { return Character(); }

}  // namespace dnd_character
