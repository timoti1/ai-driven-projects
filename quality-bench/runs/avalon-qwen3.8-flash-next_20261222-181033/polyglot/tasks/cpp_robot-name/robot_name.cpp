#include "robot_name.h"

#include <random>
#include <unordered_set>

namespace robot_name {

namespace {

std::unordered_set<std::string>& used_names() {
    static std::unordered_set<std::string> names;
    return names;
}

std::string generate_name() {
    static std::mt19937 generator(std::random_device{}());
    std::uniform_int_distribution<int> letter(0, 25);
    std::uniform_int_distribution<int> digit(0, 9);
    for (;;) {
        std::string name;
        name.push_back(static_cast<char>('A' + letter(generator)));
        name.push_back(static_cast<char>('A' + letter(generator)));
        for (int index = 0; index < 3; ++index) {
            name.push_back(static_cast<char>('0' + digit(generator)));
        }
        if (used_names().find(name) == used_names().end()) {
            used_names().insert(name);
            return name;
        }
    }
}

}  // namespace

robot::robot() { name_ = generate_name(); }

std::string robot::name() const { return name_; }

void robot::reset() { name_ = generate_name(); }

void release_names() { used_names().clear(); }

}  // namespace robot_name
