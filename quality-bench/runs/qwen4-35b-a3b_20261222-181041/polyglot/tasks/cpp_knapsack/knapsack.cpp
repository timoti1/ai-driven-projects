#include "knapsack.h"

#include <algorithm>

namespace knapsack
{

int maximum_value(int capacity, const std::vector<Item>& items)
{
    std::vector<int> dp(capacity + 1, 0);
    for (const Item& item : items) {
        for (int c = capacity; c >= item.weight; c--) {
            dp[c] = std::max(dp[c], dp[c - item.weight] + item.value);
        }
    }
    return dp[capacity];
}

} // namespace knapsack