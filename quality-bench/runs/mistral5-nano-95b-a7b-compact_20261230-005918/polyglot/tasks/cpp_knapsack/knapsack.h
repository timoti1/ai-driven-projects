#ifndef KNAPSACK_H
#define KNAPSACK_H

#include <vector>

namespace knapsack {

struct Item {
  int weight;
  int value;
};

struct Knapsack {
  int max_weight;
  std::vector<Item> items;
};

int maximum_value(int max_weight, const std::vector<Item>& items);
int maximum_value(const std::vector<Item>& items, int max_weight);
int maximum_value(const Knapsack& knapsack);

}  // namespace knapsack

#endif  // KNAPSACK_H
