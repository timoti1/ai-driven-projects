#pragma once
#include <string>
#include <vector>
namespace crypto_square {
class CryptoSquare {
  std::string text;
public:
  explicit CryptoSquare(const std::string& s): text(s) {}
  std::string ciphertext() const {
    std::string clean; for(char c: text) if(isalpha((unsigned char)c)) clean+=tolower(c);
    if(clean.empty()) return "";
    int n=clean.size(); int sz=(int)std::ceil(std::sqrt((double)n));
    while(sz*sz<n) sz++;
    std::vector<std::string> rows;
    for(int i=0;i<n;i+=sz) rows.push_back(clean.substr(i,sz));
    std::string out;
    for(int col=0; col<sz; col++) for(auto& row: rows) if(col<(int)row.size()) out+=row[col];
    return out;
  }
  int normalize_plaintext() const { return 0; }
  std::vector<int> normalize_ciphertext() const { return {}; }
  std::string plaintext() const { std::string c; for(char ch: text) if(isalpha((unsigned char)ch)) c+=tolower(ch); return c; }
};
}
