#include "clock.h"

#include <iomanip>
#include <ostream>
#include <stdexcept>

namespace date_independent {

Clock::Clock(int hour, int minute) {
  if (hour < 0 || hour > 23 || minute < 0 || minute > 59) {
    throw std::invalid_argument("Invalid time");
  }
  total_minutes_ = hour * 60 + minute;
}

Clock Clock::add_minutes(int minutes) const {
  int value = (total_minutes_ + minutes) % 1440;
  if (value < 0) value += 1440;
  return Clock(value / 60, value % 60);
}

Clock Clock::sub_minutes(int minutes) const { return add_minutes(-minutes); }

bool Clock::operator==(const Clock& other) const { return total_minutes_ == other.total_minutes_; }
int Clock::hour() const { return total_minutes_ / 60; }
int Clock::minute() const { return total_minutes_ % 60; }

std::ostream& operator<<(std::ostream& stream, const Clock& clock) {
  return stream << std::setfill('0') << std::setw(2) << clock.hour() << ':'
                << std::setw(2) << clock.minute();
}

}  // namespace date_independent
