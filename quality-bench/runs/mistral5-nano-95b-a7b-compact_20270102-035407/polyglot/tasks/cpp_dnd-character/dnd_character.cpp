#include "dnd_character.h"
#include <cstdlib>
#include <cmath>
namespace dnd_character {
static int roll_ability() {
  int dice[4];
  for (int& die : dice) die = std::rand() % 6 + 1;
  int total = dice[0] + dice[1] + dice[2] + dice[3];
  int lowest = dice[0];
  for (int die : dice) lowest = die < lowest ? die : lowest;
  return total - lowest;
}
Character::Character() {
  strength = roll_ability(); dexterity = roll_ability(); constitution = roll_ability();
  intelligence = roll_ability(); wisdom = roll_ability(); charisma = roll_ability();
  hitpoints = 10 + static_cast<int>(std::floor((constitution - 10) / 2.0));
}
Character make_character() { return Character(); }
}
