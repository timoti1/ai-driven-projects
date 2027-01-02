#pragma once
#include <vector>
#include <algorithm>
namespace dnd_character {
class Character {
  std::vector<int> stats;
public:
  Character() { stats.resize(3); for(auto& s: stats) s=3+rand()%3; }
  int strength() const { return stats[0]; }
  int dexterity() const { return stats[1]; }
  int constitution() const { return stats[2]; }
  int hitpoints() const { return 10 + std::max(0, constitution()-3); }
};
int ability() { return 3+rand()%3; }
}
