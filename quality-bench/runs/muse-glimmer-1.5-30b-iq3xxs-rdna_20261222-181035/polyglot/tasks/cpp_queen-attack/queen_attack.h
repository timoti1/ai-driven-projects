#pragma once
#include <stdexcept>
namespace queen_attack {
class Queen {
  int r,c;
public:
  Queen(int row, int col): r(row), c(col) {}
  int row() const { return r; }
  int column() const { return c; }
  bool can_attack(const Queen& o) const { return r==o.r || c==o.c || abs(r-o.r)==abs(c-o.c); }
};
bool can_attack(int r1,int c1,int r2,int c2){ return Queen(r1,c1).can_attack(Queen(r2,c2)); }
}
