#include "knapsack.h"

#include <algorithm>
#include <stdexcept>

namespace knapsack {

int maximum_value(int max_weight, const std::vector<Item>& items) {
  if (max_weight < 0) throw std::invalid_argument("Capacity cannot be negative");
  std::vector<int> values(max_weight + 1, 0);
  for (const Item& item : items) {
    if (item.weight < 0 || item.value <= 0) throw std::invalid_argument("Invalid item");
    for (int capacity = max_weight; capacity >= item.weight; --capacity) {
      values[capacity] = std::max(values[capacity], values[capacity - item.weight] + item.value);
    }
  }
  return *std::max_element(values.begin(), values.end());
}

int maximum_value(const std::vector<Item>& items, int max_weight) {
  return maximum_value(max_weight, items);
}

int maximum_value(const Knapsack& knapsack) {
  return maximum_value(knapsack.max_weight, knapsack.items);
}

}  // namespace knapsack
