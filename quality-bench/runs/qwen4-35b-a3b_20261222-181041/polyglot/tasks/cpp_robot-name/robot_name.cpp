#include "robot_name.h"

#include <cctype>
#include <cstdlib>
#include <random>
#include <stdexcept>
#include <unordered_set>

namespace robot_name {

namespace {
std::unordered_set<std::string>& used_names() {
  static std::unordered_set<std::string> names;
  return names;
}
}  // namespace

std::string Robot::generate_name() {
  static std::mt19937 rng{std::random_device{}()};
  std::uniform_int_distribution<int> letter('A', 'Z');
  std::uniform_int_distribution<int> digit(0, 9);
  std::string name;
  do {
    name.clear();
    name += static_cast<char>(letter(rng));
    name += static_cast<char>(letter(rng));
    name += static_cast<char>(digit(rng));
    name += static_cast<char>(digit(rng));
    name += static_cast<char>(digit(rng));
  } while (used_names().count(name));
  used_names().insert(name);
  return name;
}

Robot::Robot() : _name(generate_name()) {}

const std::string& Robot::name() const {
  if (_name.empty()) {
    _name = generate_name();
  }
  return _name;
}

void Robot::reset() {
  _name.clear();
  _name = generate_name();
}

void Robot::release() {
  used_names().clear();
}

}  // namespace robot_name