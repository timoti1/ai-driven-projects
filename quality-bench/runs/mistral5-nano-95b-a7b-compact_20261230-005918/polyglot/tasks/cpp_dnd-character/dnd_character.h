#pragma once

namespace dnd_character {

class Character {
 public:
  Character();
  Character(int strength, int dexterity, int constitution, int intelligence, int wisdom, int charisma);
  int strength() const;
  int dexterity() const;
  int constitution() const;
  int intelligence() const;
  int wisdom() const;
  int charisma() const;
  int hitpoints() const;

 private:
  int strength_;
  int dexterity_;
  int constitution_;
  int intelligence_;
  int wisdom_;
  int charisma_;
};

int roll();
Character make_character();

}  // namespace dnd_character
