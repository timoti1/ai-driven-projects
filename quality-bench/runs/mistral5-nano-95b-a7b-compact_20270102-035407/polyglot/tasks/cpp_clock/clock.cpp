#include "clock.h"
#include <iomanip>
#include <sstream>
namespace date_independent {
static int normalize(int minutes) { minutes %= 1440; return minutes < 0 ? minutes + 1440 : minutes; }
Clock::Clock(int hour, int minute) : minutes_(normalize(hour * 60 + minute)) {}
Clock::Clock(int minute) : minutes_(normalize(minute)) {}
std::string Clock::to_string() const {
  std::ostringstream out;
  out << std::setfill('0') << std::setw(2) << minutes_ / 60 << ':' << std::setw(2) << minutes_ % 60;
  return out.str();
}
Clock Clock::operator+(int minutes) const { return Clock(minutes_ + minutes); }
Clock Clock::operator-(int minutes) const { return Clock(minutes_ - minutes); }
bool Clock::operator==(const Clock& other) const { return minutes_ == other.minutes_; }
}
