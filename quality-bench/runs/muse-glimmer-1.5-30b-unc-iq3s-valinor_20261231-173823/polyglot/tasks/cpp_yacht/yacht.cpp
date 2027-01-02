#include "yacht.h"
#include <map>
#include <algorithm>
namespace yacht {
int yacht(const std::vector<int>& dice, Category cat){
 std::map<int,int> cnt; for(int d:dice) cnt[d]++;
 int sum=0; for(int d:dice) sum+=d;
 switch(cat){
  case Category::Ones: return cnt[1]*1; case Category::Twos: return cnt[2]*2; case Category::Threes: return cnt[3]*3; case Category::Fours: return cnt[4]*4; case Category::Fives: return cnt[5]*5; case Category::Sixes: return cnt[6]*6;
  case Category::FullHouse: if(cnt.size()==2&&(cnt.begin()->second==3||cnt.begin()->second==2)) return sum; return 0;
  case Category::FourOfAKind: for(auto& kv:cnt) if(kv.second>=4) return kv.first*4; return 0;
  case Category::LittleStraight: { std::vector<int> s; for(auto& kv:cnt) if(kv.second>0) s.push_back(kv.first); std::sort(s.begin(),s.end()); return (s==std::vector<int>({1,2,3,4,5}))?30:0; }
  case Category::BigStraight: { std::vector<int> s; for(auto& kv:cnt) if(kv.second>0) s.push_back(kv.first); std::sort(s.begin(),s.end()); return (s==std::vector<int>({2,3,4,5,6}))?30:0; }
  case Category::Choice: return sum;
  case Category::Yacht: return cnt.size()==1?50:0;
 }
 return 0;
}
}