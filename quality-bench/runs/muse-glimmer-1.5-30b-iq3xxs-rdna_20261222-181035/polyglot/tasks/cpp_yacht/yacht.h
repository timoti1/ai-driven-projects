#pragma once
#include <vector>
#include <algorithm>
namespace yacht {
enum class Category { ones, twos, threes, fours, fives, sixes, full_house, four_of_a_kind, little_straight, big_straight, choice, yacht };
int score(const std::vector<int>& dice, Category cat){
  int sum=0; for(int d: dice) sum+=d;
  switch(cat){
    case Category::ones: return std::count(dice.begin(), dice.end(), 1);
    case Category::twos: return 2*std::count(dice.begin(), dice.end(), 2);
    case Category::threes: return 3*std::count(dice.begin(), dice.end(), 3);
    case Category::fours: return 4*std::count(dice.begin(), dice.end(), 4);
    case Category::fives: return 5*std::count(dice.begin(), dice.end(), 5);
    case Category::sixes: return 6*std::count(dice.begin(), dice.end(), 6);
    case Category::full_house: { std::vector<int> counts(7,0); for(int d: dice) counts[d]++; bool has3=false,has2=false; for(int c: counts) if(c==3) has3=true; if(c==2) has2=true; return (has3&&has2)?sum:0; }
    case Category::four_of_a_kind: { std::vector<int> counts(7,0); for(int d: dice) counts[d]++; for(int i=1;i<=6;i++) if(counts[i]>=4) return 4*i; return 0; }
    case Category::little_straight: { std::vector<int> s=dice; std::sort(s.begin(), s.end()); return s==std::vector<int>{1,2,3,4,5}?30:0; }
    case Category::big_straight: { std::vector<int> s=dice; std::sort(s.begin(), s.end()); return s==std::vector<int>{2,3,4,5,6}?30:0; }
    case Category::choice: return sum;
    case Category::yacht: { std::vector<int> counts(7,0); for(int d: dice) counts[d]++; return *std::max_element(counts.begin(), counts.end())==5?50:0; }
  }
  return 0;
}
}
