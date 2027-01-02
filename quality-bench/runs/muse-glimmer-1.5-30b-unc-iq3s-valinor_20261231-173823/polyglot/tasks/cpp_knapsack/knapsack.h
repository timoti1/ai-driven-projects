#pragma once
#include <vector>
namespace knapsack {
struct Item { int weight; int value; };
int maximum_value(const std::vector<Item>&, int);
}