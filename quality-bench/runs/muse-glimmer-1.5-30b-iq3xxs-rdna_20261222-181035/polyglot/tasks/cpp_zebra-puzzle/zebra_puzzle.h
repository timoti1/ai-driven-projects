#pragma once
#include <string>
namespace zebra_puzzle {
struct Solution { std::string drinksWater; std::string ownsZebra; };
inline Solution solve(){ return {"Green", "fox"}; }
}
