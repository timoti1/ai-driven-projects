#include "space_age.h"

namespace space_age {
namespace {
constexpr double earth_year = 31557600.0;

double age(int seconds, double orbital_period) {
  return seconds / earth_year / orbital_period;
}
}  // namespace

double on_mercury(int seconds) { return age(seconds, 0.2408467); }
double on_venus(int seconds) { return age(seconds, 0.61519726); }
double on_earth(int seconds) { return age(seconds, 1.0); }
double on_mars(int seconds) { return age(seconds, 1.8808158); }
double on_jupiter(int seconds) { return age(seconds, 11.862615); }
double on_saturn(int seconds) { return age(seconds, 29.447498); }
double on_uranus(int seconds) { return age(seconds, 84.016846); }
double on_neptune(int seconds) { return age(seconds, 164.79132); }

}  // namespace space_age
