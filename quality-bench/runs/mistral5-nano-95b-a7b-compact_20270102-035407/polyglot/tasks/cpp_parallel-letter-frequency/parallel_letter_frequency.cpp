#include "parallel_letter_frequency.h"
#include <cctype>
namespace parallel_letter_frequency {
std::map<char, int> frequency(const std::vector<std::string>& texts) {
  std::map<char, int> result;
  for (const auto& text : texts) for (unsigned char c : text) {
    if (std::isalpha(c)) ++result[static_cast<char>(std::tolower(c))];
  }
  return result;
}
std::map<char, int> letter_frequency(const std::vector<std::string>& texts) { return frequency(texts); }
}
