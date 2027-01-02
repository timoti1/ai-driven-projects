#if !defined(QUEEN_ATTACK_H)
#define QUEEN_ATTACK_H

#include <ostream>
#include <stdexcept>
#include <string>
#include <utility>

namespace queen_attack {

class chess_board {
   public:
    chess_board(int white_row = 7, int white_column = 3, int black_row = 0,
                int black_column = 3);
    chess_board(std::pair<int, int> white, std::pair<int, int> black);

    int white_row() const;
    int white_column() const;
    int black_row() const;
    int black_column() const;

    std::pair<int, int> white() const;
    std::pair<int, int> black() const;

    bool can_attack() const;
    explicit operator bool() const;

    std::string to_string() const;
    friend std::ostream& operator<<(std::ostream& out, const chess_board& board);

   private:
    void validate() const;

    int white_row_;
    int white_column_;
    int black_row_;
    int black_column_;
};

}  // namespace queen_attack

#endif  // QUEEN_ATTACK_H
