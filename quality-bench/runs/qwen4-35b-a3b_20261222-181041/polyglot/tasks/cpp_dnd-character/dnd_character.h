#pragma once

namespace dnd_character {

class Character {
public:
  Character();

  int strength;
  int dexterity;
  int constitution;
  int intelligence;
  int wisdom;
  int charisma;
  int hitpoints;

  int modifier(int ability) const;

private:
  static int ability_score();
  static int roll_dice();
};

}  // namespace dnd_character