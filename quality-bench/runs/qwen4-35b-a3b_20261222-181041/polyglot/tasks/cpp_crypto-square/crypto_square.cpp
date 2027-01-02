#include "crypto_square.h"

#include <cctype>
#include <cmath>

namespace crypto_square {

CryptoSquare::CryptoSquare(const std::string& text) : _text(text) {
  for (char c : text) {
    if (std::isalnum(static_cast<unsigned char>(c))) {
      _normalized += static_cast<char>(std::tolower(static_cast<unsigned char>(c)));
    }
  }
  int len = static_cast<int>(_normalized.length());
  _size = len == 0 ? 0 : static_cast<int>(std::ceil(std::sqrt(static_cast<double>(len))));
}

std::string CryptoSquare::normalized() const {
  return _normalized;
}

std::string CryptoSquare::ciphertext() const {
  if (_size == 0) return "";
  std::string result;
  bool first = true;
  for (int c = 0; c < _size; c++) {
    std::string chunk;
    for (int r = 0; r < _size; r++) {
      int idx = r * _size + c;
      if (idx < static_cast<int>(_normalized.length())) {
        chunk += _normalized[idx];
      }
    }
    if (!first) result += " ";
    result += chunk;
    first = false;
  }
  return result;
}

}  // namespace crypto_square