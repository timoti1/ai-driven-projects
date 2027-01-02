#include "knapsack.h"

#include <algorithm>
#include <vector>

namespace knapsack {

int maximum_value(int capacity, const std::vector<Item>& items) {
    if (capacity < 0) {
        return 0;
    }
    std::vector<int> best(static_cast<std::size_t>(capacity + 1), 0);
    for (const Item& item : items) {
        for (int weight = capacity; weight >= item.weight; --weight) {
            const int candidate =
                best[static_cast<std::size_t>(weight - item.weight)] + item.value;
            best[static_cast<std::size_t>(weight)] =
                std::max(best[static_cast<std::size_t>(weight)], candidate);
        }
    }
    return best[static_cast<std::size_t>(capacity)];
}

int maximum_value(const std::vector<Item>& items, int capacity) {
    return maximum_value(capacity, items);
}

}  // namespace knapsack
