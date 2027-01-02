#pragma once
#include <string>
namespace diamond {
std::string make_diamond(char c) {
  if(c<'A'||c>'Z') return "";
  int n=c-'A';
  std::string out;
  for(int i=0;i<=n;i++){
    std::string s( (n-i), ' '); s+=c-'A'+i; if(i>0) s+=' '+(2*i-1); s+=c-'A'+i; out+=s+'\n';
  }
  for(int i=n-1;i>=0;i--){
    std::string s( (n-i), ' '); s+=c-'A'+i; if(i>0) s+=' '+(2*i-1); s+=c-'A'+i; out+=s+'\n';
  }
  if(!out.empty()) out.pop_back();
  return out;
}
std::string diamond(char c){ return make_diamond(c); }
}
