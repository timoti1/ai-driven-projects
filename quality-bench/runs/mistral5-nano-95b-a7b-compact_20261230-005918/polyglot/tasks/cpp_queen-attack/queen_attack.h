#if !defined(QUEEN_ATTACK_H)
#define QUEEN_ATTACK_H

#include <utility>

namespace queen_attack {

class QueenAttack {
 public:
  QueenAttack(int white_row, int white_column, int black_row, int black_column);
  QueenAttack(std::pair<int, int> white, std::pair<int, int> black);
  bool can_attack() const;

 private:
  int white_row_;
  int white_column_;
  int black_row_;
  int black_column_;
};

bool can_attack(int white_row, int white_column, int black_row, int black_column);
bool can_attack(std::pair<int, int> white, std::pair<int, int> black);
bool can_attack(const QueenAttack& queens);

}  // namespace queen_attack

#endif  // QUEEN_ATTACK_H
