#include "diamond.h"
namespace diamond {
std::string diamond(char letter){
 int n=letter-'A'; std::string out;
 for(int i=0;i<=n;i++){ std::string row(2*n+1,' '); int pos1=n-i, pos2=n+i; row[pos1]=char('A'+i); if(pos2!=pos1) row[pos2]=char('A'+i); out+=row+"\n"; }
 for(int i=n-1;i>=0;i--){ std::string row(2*n+1,' '); int pos1=n-i, pos2=n+i; row[pos1]=char('A'+i); if(pos2!=pos1) row[pos2]=char('A'+i); out+=row+"\n"; }
 if(!out.empty()) out.pop_back();
 return out;
}
}