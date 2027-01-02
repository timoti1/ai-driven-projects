#include "clock.h"

#include <cstdio>

namespace date_independent {

Clock::Clock(int hour, int minute) : _hour(hour), _minute(minute) {
  normalize();
}

void Clock::normalize() {
  int total = _hour * 60 + _minute;
  total = ((total % 1440) + 1440) % 1440;
  _hour = total / 60;
  _minute = total % 60;
}

Clock& Clock::plus(int minutes) {
  _minute += minutes;
  normalize();
  return *this;
}

Clock& Clock::minus(int minutes) {
  _minute -= minutes;
  normalize();
  return *this;
}

Clock& Clock::operator+=(int minutes) { return plus(minutes); }
Clock& Clock::operator-=(int minutes) { return minus(minutes); }

std::string Clock::display() const {
  char buf[8];
  std::snprintf(buf, sizeof(buf), "%02d:%02d", _hour, _minute);
  return std::string(buf);
}

}  // namespace date_independent