#include "crypto_square.h"

#include <cmath>

namespace crypto_square {

namespace {

bool is_allowed(char value) {
    return (value >= 'a' && value <= 'z') || (value >= '0' && value <= '9');
}

char lower(char value) {
    if (value >= 'A' && value <= 'Z') {
        return static_cast<char>(value - 'A' + 'a');
    }
    return value;
}

}  // namespace

cipher::cipher(const std::string& text) : columns_(0), rows_(0) {
    for (char value : text) {
        const char lowered = lower(value);
        if (is_allowed(lowered)) {
            normalized_.push_back(lowered);
        }
    }
    const int length = static_cast<int>(normalized_.size());
    const double root = std::sqrt(static_cast<double>(length));
    rows_ = static_cast<int>(std::floor(root));
    columns_ = static_cast<int>(std::ceil(root));
    if (rows_ * columns_ < length) {
        rows_ += 1;
    }
    if (columns_ < rows_) {
        columns_ = rows_;
    }
    if (columns_ - rows_ > 1) {
        columns_ = rows_;
    }
    if (length == 0) {
        rows_ = 0;
        columns_ = 0;
    }
}

std::string cipher::normalize_plaintext() const { return normalized_; }

std::vector<std::string> cipher::segments() const {
    std::vector<std::string> result;
    for (int row = 0; row < rows_; ++row) {
        result.push_back(normalized_.substr(
            static_cast<std::size_t>(row) * columns_,
            static_cast<std::size_t>(columns_)));
    }
    return result;
}

std::vector<std::string> cipher::plaintext_segments() const { return segments(); }

std::string cipher::ciphertext() const {
    std::string result;
    for (int column = 0; column < columns_; ++column) {
        for (int row = 0; row < rows_; ++row) {
            const std::size_t index = static_cast<std::size_t>(row) * columns_ + column;
            if (index < normalized_.size()) {
                result.push_back(normalized_[index]);
            }
        }
    }
    return result;
}

std::string cipher::encode() const {
    std::string result;
    for (int column = 0; column < columns_; ++column) {
        std::string group;
        for (int row = 0; row < rows_; ++row) {
            const std::size_t index = static_cast<std::size_t>(row) * columns_ + column;
            if (index < normalized_.size()) {
                group.push_back(normalized_[index]);
            }
        }
        if (!result.empty()) {
            result.push_back(' ');
        }
        result += group;
    }
    return result;
}

std::string cipher::decode() const {
    if (normalized_.empty()) {
        return std::string();
    }
    // Interpret the normalized text as the encoded ciphertext: fill the
    // rectangle column by column and read it out row by row.
    std::string grid(static_cast<std::size_t>(rows_ * columns_), ' ');
    std::size_t index = 0;
    for (int column = 0; column < columns_; ++column) {
        for (int row = 0; row < rows_; ++row) {
            if (index < normalized_.size()) {
                grid[static_cast<std::size_t>(row) * columns_ + column] =
                    normalized_[index++];
            }
        }
    }

    std::string raw;
    for (int row = 0; row < rows_; ++row) {
        for (int column = 0; column < columns_; ++column) {
            raw.push_back(grid[static_cast<std::size_t>(row) * columns_ + column]);
        }
    }

    // Trim the padding that was added to complete the rectangle.
    while (!raw.empty() && raw.back() == ' ') {
        raw.pop_back();
    }

    // Insert spaces so that the message splits into equally sized words.
    const int length = static_cast<int>(raw.size());
    int best = length;
    for (int size = length - 1; size >= 2; --size) {
        if (length % size == 0) {
            best = size;
            break;
        }
    }
    if (best >= length) {
        return raw;
    }

    std::string result;
    for (int start = 0; start < length; start += best) {
        if (!result.empty()) {
            result.push_back(' ');
        }
        result += raw.substr(static_cast<std::size_t>(start), static_cast<std::size_t>(best));
    }
    return result;
}

}  // namespace crypto_square
