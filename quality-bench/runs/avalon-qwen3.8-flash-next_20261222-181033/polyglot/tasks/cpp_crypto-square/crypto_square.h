#if !defined(CRYPTO_SQUARE_H)
#define CRYPTO_SQUARE_H

#include <string>
#include <vector>

namespace crypto_square {

class cipher {
   public:
    explicit cipher(const std::string& text);

    std::string normalize_plaintext() const;
    std::vector<std::string> plaintext_segments() const;
    std::string ciphertext() const;
    std::string encode() const;
    std::string decode() const;

   private:
    std::string normalized_;
    int columns_;
    int rows_;

    std::vector<std::string> segments() const;
};

}  // namespace crypto_square

#endif  // CRYPTO_SQUARE_H
