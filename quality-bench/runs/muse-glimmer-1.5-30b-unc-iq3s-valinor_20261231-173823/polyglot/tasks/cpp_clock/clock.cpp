#include "clock.h"
#include <sstream>
#include <iomanip>
namespace date_independent {
Clock::Clock(int hour, int minute){ int total=((hour*60+minute)%1440+1440)%1440; minutes_=total; }
std::string Clock::to_string() const { std::ostringstream ss; ss<<std::setw(2)<<std::setfill('0')<<(minutes_/60)<<":"<<std::setw(2)<<(minutes_%60); return ss.str(); }
Clock Clock::add(int m) const { return Clock(0, minutes_+m); }
Clock Clock::subtract(int m) const { return Clock(0, minutes_-m); }
bool Clock::operator==(const Clock& o) const { return minutes_==o.minutes_; }
}