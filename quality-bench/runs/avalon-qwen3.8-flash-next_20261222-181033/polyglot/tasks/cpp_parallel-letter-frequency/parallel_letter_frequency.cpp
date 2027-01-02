#include "parallel_letter_frequency.h"

#include <cctype>

namespace parallel_letter_frequency {

namespace {

std::map<char, int> count_letters(const std::vector<std::string>& texts) {
    std::map<char, int> result;
    for (const std::string& text : texts) {
        for (char letter : text) {
            const unsigned char value = static_cast<unsigned char>(letter);
            if (std::isalpha(value)) {
                result[static_cast<char>(std::tolower(value))] += 1;
            }
        }
    }
    return result;
}

}  // namespace

std::map<char, int> frequency(const std::vector<std::string>& texts) {
    return count_letters(texts);
}

std::map<char, int> frequency(const std::vector<std::string_view>& texts) {
    std::vector<std::string> copies;
    copies.reserve(texts.size());
    for (std::string_view text : texts) {
        copies.emplace_back(text);
    }
    return count_letters(copies);
}

}  // namespace parallel_letter_frequency
