#include "crypto_square.h"
#include <algorithm>
#include <sstream>
#include <cmath>
namespace crypto_square {
CryptoSquare::CryptoSquare(const std::string& s){ for(char c:s){ if(c>='a'&&c<='z') plain_+=c; else if(c>='A'&&c<='Z') plain_+=char(c-'A'+'a'); else if(c>='0'&&c<='9') plain_+=c; } }
std::string CryptoSquare::ciphertext() const { int n=plain_.size(); int cols=ceil(std::sqrt((double)n)); int rows=ceil((double)n/cols); std::string out; for(int c=0;c<cols;c++){ for(int r=0;r<rows;r++){ int idx=r*cols+c; if(idx<n) out+=plain_[idx]; } out+=' '; } if(!out.empty()) out.pop_back(); return out; }
}