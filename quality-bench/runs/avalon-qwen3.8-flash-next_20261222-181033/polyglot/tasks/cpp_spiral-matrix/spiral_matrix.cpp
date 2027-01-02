#include "spiral_matrix.h"

#include <cmath>

namespace spiral_matrix {

std::vector<std::string> spiral_matrix(const std::string& text) {
    const int length = static_cast<int>(text.size());
    if (length == 0) {
        return {};
    }
    int size = static_cast<int>(std::ceil(std::sqrt(static_cast<double>(length))));

    std::vector<std::string> grid(
        static_cast<std::size_t>(size),
        std::string(static_cast<std::size_t>(size), ' '));

    int row = 0;
    int column = 0;
    int direction_row = 0;
    int direction_column = 1;

    for (int index = 0; index < length; ++index) {
        grid[static_cast<std::size_t>(row)][static_cast<std::size_t>(column)] =
            text[static_cast<std::size_t>(index)];
        const int next_row = row + direction_row;
        const int next_column = column + direction_column;
        const bool hit_wall = next_row < 0 || next_row >= size || next_column < 0 ||
                              next_column >= size;
        const bool hit_used =
            !hit_wall &&
            grid[static_cast<std::size_t>(next_row)][static_cast<std::size_t>(next_column)] !=
                ' ';
        if (hit_wall || hit_used) {
            const int temporary = direction_row;
            direction_row = direction_column;
            direction_column = -temporary;
        }
        row += direction_row;
        column += direction_column;
    }
    return grid;
}

std::vector<std::string> spiralize(const std::string& text) {
    return spiral_matrix(text);
}

}  // namespace spiral_matrix
