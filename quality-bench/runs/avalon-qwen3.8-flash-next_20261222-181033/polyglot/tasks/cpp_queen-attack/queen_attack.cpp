#include "queen_attack.h"

#include <cstdlib>

namespace queen_attack {

chess_board::chess_board(int white_row, int white_column, int black_row,
                         int black_column)
    : white_row_(white_row),
      white_column_(white_column),
      black_row_(black_row),
      black_column_(black_column) {
    validate();
}

chess_board::chess_board(std::pair<int, int> white, std::pair<int, int> black)
    : white_row_(white.first),
      white_column_(white.second),
      black_row_(black.first),
      black_column_(black.second) {
    validate();
}

void chess_board::validate() const {
    if (white_row_ < 0 || white_row_ > 7) {
        throw std::domain_error("white must be on the board");
    }
    if (white_column_ < 0 || white_column_ > 7) {
        throw std::domain_error("white must be on the board");
    }
    if (black_row_ < 0 || black_row_ > 7) {
        throw std::domain_error("black must be on the board");
    }
    if (black_column_ < 0 || black_column_ > 7) {
        throw std::domain_error("black must be on the board");
    }
    if (white_row_ == black_row_ && white_column_ == black_column_) {
        throw std::domain_error("queens cannot occupy the same space");
    }
}

int chess_board::white_row() const { return white_row_; }
int chess_board::white_column() const { return white_column_; }
int chess_board::black_row() const { return black_row_; }
int chess_board::black_column() const { return black_column_; }

std::pair<int, int> chess_board::white() const {
    return std::make_pair(white_row_, white_column_);
}

std::pair<int, int> chess_board::black() const {
    return std::make_pair(black_row_, black_column_);
}

bool chess_board::can_attack() const {
    if (white_row_ == black_row_ || white_column_ == black_column_) {
        return true;
    }
    return std::abs(white_row_ - black_row_) == std::abs(white_column_ - black_column_);
}

chess_board::operator bool() const { return can_attack(); }

std::string chess_board::to_string() const {
    std::string result;
    for (int row = 0; row < 8; ++row) {
        for (int column = 0; column < 8; ++column) {
            if (row == black_row_ && column == black_column_) {
                result.push_back('B');
            } else if (row == white_row_ && column == white_column_) {
                result.push_back('W');
            } else {
                result.push_back('_');
            }
            if (column != 7) {
                result.push_back(' ');
            }
        }
        if (row != 7) {
            result.push_back('\n');
        }
    }
    return result;
}

std::ostream& operator<<(std::ostream& out, const chess_board& board) {
    return out << board.to_string();
}

}  // namespace queen_attack
