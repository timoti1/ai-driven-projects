#pragma once
#include <vector>
namespace knapsack {
struct Item { int weight; int value; };
int max_value(int capacity, const std::vector<Item>& items) {
  std::vector<int> dp(capacity+1,0);
  for(auto& it: items) for(int c=capacity; c>=it.weight; c--) dp[c]=std::max(dp[c], dp[c-it.weight]+it.value);
  return dp[capacity];
}
}
