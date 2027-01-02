#include "knapsack.h"
#include <algorithm>
namespace knapsack {
int maximum_value(int max_weight, const std::vector<Item>& items) {
  std::vector<int> dp(max_weight + 1, 0);
  for (const auto& item : items) {
    for (int capacity = max_weight; capacity >= item.weight; --capacity) dp[capacity] = std::max(dp[capacity], dp[capacity - item.weight] + item.value);
  }
  return dp[max_weight];
}
}
