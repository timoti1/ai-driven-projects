#pragma once
#include <string>
namespace date_independent {
class Clock {
  int mins;
public:
  Clock(int h=0, int m=0) { mins = ((h*60+m)%1440+1440)%1440; }
  int hours() const { return mins/60; }
  int minutes() const { return mins%60; }
  Clock operator+(int m) const { return Clock(0, mins+m); }
  Clock operator-(int m) const { return Clock(0, mins-m); }
  bool operator==(const Clock& o) const { return mins==o.mins; }
  bool operator!=(const Clock& o) const { return mins!=o.mins; }
  std::string to_string() const { char buf[8]; std::snprintf(buf,sizeof(buf),"%02d:%02d",hours(),minutes()); return buf; }
  friend std::ostream& operator<<(std::ostream& os, const Clock& c){ return os<<c.to_string(); }
};
}
