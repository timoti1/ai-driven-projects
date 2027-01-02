#if !defined(CLOCK_H)
#define CLOCK_H

#include <iosfwd>

namespace date_independent {

class Clock {
 public:
  Clock(int hour, int minute);
  Clock add_minutes(int minutes) const;
  Clock sub_minutes(int minutes) const;
  bool operator==(const Clock& other) const;
  int hour() const;
  int minute() const;

 private:
  int total_minutes_;
};

std::ostream& operator<<(std::ostream& stream, const Clock& clock);

}  // namespace date_independent

#endif  // CLOCK_H
