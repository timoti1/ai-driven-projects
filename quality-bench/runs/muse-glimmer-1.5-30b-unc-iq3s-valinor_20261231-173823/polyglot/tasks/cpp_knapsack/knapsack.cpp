#include "knapsack.h"
#include <algorithm>
namespace knapsack {
int maximum_value(const std::vector<Item>& items, int capacity){
 std::vector<int> dp(capacity+1,0);
 for(auto& it: items){ for(int cap=capacity; cap>=it.weight; --cap) dp[cap]=std::max(dp[cap], dp[cap-it.weight]+it.value); }
 return dp[capacity];
}
}