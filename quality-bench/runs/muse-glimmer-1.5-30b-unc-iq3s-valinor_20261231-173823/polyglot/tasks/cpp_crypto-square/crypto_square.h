#pragma once
#include <string>
namespace crypto_square {
class CryptoSquare {
 public: explicit CryptoSquare(const std::string&); std::string ciphertext() const;
 private: std::string plain_;
};
}