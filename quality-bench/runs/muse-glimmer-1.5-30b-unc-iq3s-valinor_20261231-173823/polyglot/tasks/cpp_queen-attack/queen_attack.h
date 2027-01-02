#pragma once
#include <utility>
#include <stdexcept>
namespace queen_attack {
class Queen {
 public: Queen(std::pair<int,int>, std::pair<int,int>); bool can_attack() const;
 private: std::pair<int,int> black_, white_;
};
}