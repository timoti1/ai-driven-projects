#include "queen_attack.h"
#include <cstdlib>
namespace queen_attack {
Queen::Queen(std::pair<int,int> black, std::pair<int,int> white):black_(black),white_(white){ if(black.first<0||black.first>7||black.second<0||black.second>7||white.first<0||white.first>7||white.second<0||white.second>7) throw std::domain_error("out of bounds"); if(black==white) throw std::domain_error("same"); }
bool Queen::can_attack() const { return black_.first==white_.first||black_.second==white_.second||std::abs(black_.first-white_.first)==std::abs(black_.second-white_.second); }
}