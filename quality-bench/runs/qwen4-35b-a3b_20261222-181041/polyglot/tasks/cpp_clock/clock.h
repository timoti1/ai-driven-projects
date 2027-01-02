#if !defined(CLOCK_H)
#define CLOCK_H

#include <ostream>
#include <string>

namespace date_independent {

class Clock {
public:
  explicit Clock(int hour, int minute);

  Clock& plus(int minutes);
  Clock& minus(int minutes);
  Clock& operator+=(int minutes);
  Clock& operator-=(int minutes);

  friend bool operator==(const Clock& a, const Clock& b) {
    return a._hour == b._hour && a._minute == b._minute;
  }
  friend bool operator!=(const Clock& a, const Clock& b) {
    return !(a == b);
  }

  std::string display() const;
  int hour() const { return _hour; }
  int minute() const { return _minute; }

private:
  int _hour;
  int _minute;

  void normalize();
};

}  // namespace date_independent

#endif // CLOCK_H