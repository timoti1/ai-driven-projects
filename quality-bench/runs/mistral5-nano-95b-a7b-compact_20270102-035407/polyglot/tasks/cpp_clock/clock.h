#if !defined(CLOCK_H)
#define CLOCK_H
#include <string>
namespace date_independent {
class Clock {
 public:
  Clock(int hour, int minute);
  explicit Clock(int minute);
  std::string to_string() const;
  Clock operator+(int minutes) const;
  Clock operator-(int minutes) const;
  bool operator==(const Clock& other) const;
 private:
  int minutes_;
};
}
#endif
