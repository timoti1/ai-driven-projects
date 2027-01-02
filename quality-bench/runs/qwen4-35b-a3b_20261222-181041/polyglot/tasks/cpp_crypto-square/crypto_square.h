#if !defined(CRYPTO_SQUARE_H)
#define CRYPTO_SQUARE_H

#include <string>

namespace crypto_square {

class CryptoSquare {
public:
  explicit CryptoSquare(const std::string& text);

  std::string normalized() const;
  std::string ciphertext() const;

private:
  std::string _text;
  std::string _normalized;
  int _size;
};

}  // namespace crypto_square

#endif // CRYPTO_SQUARE_H