#include "dnd_character.h"

#include <algorithm>
#include <random>
#include <vector>

namespace dnd_character {

namespace {

int roll_ability() {
    static std::mt19937 generator(std::random_device{}());
    std::uniform_int_distribution<int> die(1, 6);
    std::vector<int> dice;
    for (int index = 0; index < 4; ++index) {
        dice.push_back(die(generator));
    }
    std::sort(dice.begin(), dice.end());
    return dice[1] + dice[2] + dice[3];
}

}  // namespace

int ability_modifier(int score) {
    const int difference = score - 10;
    int modifier = difference / 2;
    if (difference % 2 != 0 && difference < 0) {
        modifier -= 1;
    }
    return modifier;
}

int modifier(int score) { return ability_modifier(score); }

int ability_score() { return roll_ability(); }

Character::Character()
    : strength(roll_ability()),
      dexterity(roll_ability()),
      constitution(roll_ability()),
      intelligence(roll_ability()),
      wisdom(roll_ability()),
      charisma(roll_ability()) {
    hitpoints = 10 + ability_modifier(constitution);
}

Character make_character() { return Character(); }

Character character() { return Character(); }

}  // namespace dnd_character
