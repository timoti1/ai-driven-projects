#if !defined(QUEEN_ATTACK_H)
#define QUEEN_ATTACK_H

#include <string>
#include <utility>

namespace queen_attack {

class ChessBoard {
public:
  ChessBoard(std::pair<int, int> white, std::pair<int, int> black);

  bool can_attack() const;

  std::pair<int, int> white_queen() const { return _white; }
  std::pair<int, int> black_queen() const { return _black; }

  std::string to_string() const;

private:
  std::pair<int, int> _white;
  std::pair<int, int> _black;
};

}  // namespace queen_attack

#endif // QUEEN_ATTACK_H