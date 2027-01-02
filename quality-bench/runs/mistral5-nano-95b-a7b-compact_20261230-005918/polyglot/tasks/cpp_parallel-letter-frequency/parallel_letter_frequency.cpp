#include "parallel_letter_frequency.h"

#include <cctype>

namespace parallel_letter_frequency {

std::map<char, int> frequency(const std::vector<std::string>& texts) {
  std::map<char, int> result;
  for (const std::string& text : texts) {
    for (unsigned char character : text) {
      if (std::isalpha(character)) ++result[static_cast<char>(std::tolower(character))];
    }
  }
  return result;
}

std::map<char, int> letter_frequency(const std::vector<std::string>& texts) {
  return frequency(texts);
}

}  // namespace parallel_letter_frequency
