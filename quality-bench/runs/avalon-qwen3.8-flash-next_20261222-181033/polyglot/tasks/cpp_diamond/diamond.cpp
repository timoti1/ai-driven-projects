#include "diamond.h"

#include <string>
#include <vector>

namespace diamond {

namespace {

std::string row(char letter, int index, int size) {
    std::string line(static_cast<std::size_t>(2 * size - 1), ' ');
    line[static_cast<std::size_t>(size - 1 - index)] = letter;
    line[static_cast<std::size_t>(size - 1 + index)] = letter;
    return line;
}

}  // namespace

std::vector<std::string> rows(char letter) {
    const int size = letter - 'A' + 1;
    std::vector<std::string> result;
    if (size <= 0) {
        return result;
    }
    for (int index = 0; index < size; ++index) {
        result.push_back(row(static_cast<char>('A' + index), index, size));
    }
    for (int index = size - 2; index >= 0; --index) {
        result.push_back(row(static_cast<char>('A' + index), index, size));
    }
    return result;
}

std::vector<std::string> make_diamond(char letter) { return rows(letter); }

}  // namespace diamond
