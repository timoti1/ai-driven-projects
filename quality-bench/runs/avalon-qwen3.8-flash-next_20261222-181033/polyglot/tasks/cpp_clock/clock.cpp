#include "clock.h"

#include <iomanip>

namespace date_independent {

namespace {
constexpr int MINUTES_PER_DAY = 24 * 60;
}

clock::clock(int total_minutes) : minutes_(total_minutes) { normalize(); }

clock clock::at(int hours, int minutes) {
    return clock(hours * 60 + minutes);
}

void clock::normalize() {
    minutes_ %= MINUTES_PER_DAY;
    if (minutes_ < 0) {
        minutes_ += MINUTES_PER_DAY;
    }
}

clock& clock::plus(int minutes) {
    minutes_ += minutes;
    normalize();
    return *this;
}

clock& clock::minus(int minutes) {
    minutes_ -= minutes;
    normalize();
    return *this;
}

bool clock::operator==(const clock& other) const {
    return minutes_ == other.minutes_;
}

bool clock::operator!=(const clock& other) const { return !(*this == other); }

std::string clock::to_string() const {
    std::ostringstream out;
    out << std::setfill('0') << std::setw(2) << minutes_ / 60 << ":" << std::setw(2)
        << minutes_ % 60;
    return out.str();
}

std::ostream& operator<<(std::ostream& out, const clock& value) {
    out << std::setfill('0') << std::setw(2) << value.minutes_ / 60 << ":" << std::setw(2)
        << value.minutes_ % 60;
    return out;
}

}  // namespace date_independent
