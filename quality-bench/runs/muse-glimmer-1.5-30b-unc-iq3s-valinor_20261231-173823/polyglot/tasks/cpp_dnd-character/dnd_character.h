#pragma once
namespace dnd_character {
class Character {
 public: Character(); int get_strength() const; int get_dexterity() const; int get_constitution() const; int get_intelligence() const; int get_charisma() const; int get_wisdom() const; static int get_modifier(int);
 private: int s_,d_,c_,i_,ch_,w_;
};
}