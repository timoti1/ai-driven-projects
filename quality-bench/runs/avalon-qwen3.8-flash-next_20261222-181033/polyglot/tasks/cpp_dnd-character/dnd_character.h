#pragma once

#include <random>

namespace dnd_character {

int ability_modifier(int score);
int modifier(int score);
int ability_score();

struct Character {
    int strength;
    int dexterity;
    int constitution;
    int intelligence;
    int wisdom;
    int charisma;
    int hitpoints;

    Character();
};

Character make_character();
Character character();

}  // namespace dnd_character
