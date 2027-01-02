#if !defined(QUEEN_ATTACK_H)
#define QUEEN_ATTACK_H
namespace queen_attack {
class Queen {
 public:
  Queen(int row, int column);
  bool can_attack(const Queen& other) const;
  int row;
  int column;
};
bool can_attack(const Queen& first, const Queen& second);
}
#endif
