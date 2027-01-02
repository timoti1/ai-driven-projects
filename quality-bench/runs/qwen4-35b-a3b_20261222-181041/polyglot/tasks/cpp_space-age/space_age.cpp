#include "space_age.h"

namespace space_age {

namespace {
constexpr double EARTH_YEAR_SECONDS = 31557600.0;
}

SpaceAge::SpaceAge(int64_t seconds) : _seconds(seconds) {}

double SpaceAge::orbital_period(Planet planet) {
  switch (planet) {
    case Planet::Mercury: return 0.2408467;
    case Planet::Venus:   return 0.61519726;
    case Planet::Earth:   return 1.0;
    case Planet::Mars:    return 1.8808158;
    case Planet::Jupiter: return 11.862615;
    case Planet::Saturn:  return 29.447498;
    case Planet::Uranus:  return 84.016846;
    case Planet::Neptune: return 164.79132;
  }
  return 1.0;
}

double SpaceAge::age_on(Planet planet) const {
  return _seconds / (EARTH_YEAR_SECONDS * orbital_period(planet));
}

double SpaceAge::on_earth() const { return age_on(Planet::Earth); }
double SpaceAge::on_mercury() const { return age_on(Planet::Mercury); }
double SpaceAge::on_venus() const { return age_on(Planet::Venus); }
double SpaceAge::on_mars() const { return age_on(Planet::Mars); }
double SpaceAge::on_jupiter() const { return age_on(Planet::Jupiter); }
double SpaceAge::on_saturn() const { return age_on(Planet::Saturn); }
double SpaceAge::on_uranus() const { return age_on(Planet::Uranus); }
double SpaceAge::on_neptune() const { return age_on(Planet::Neptune); }

}  // namespace space_age