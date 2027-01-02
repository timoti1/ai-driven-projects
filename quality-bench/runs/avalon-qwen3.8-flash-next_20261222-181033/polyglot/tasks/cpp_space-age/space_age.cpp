#include "space_age.h"

namespace space_age {

namespace {
constexpr double EARTH_YEAR_IN_SECONDS = 31557600.0;
}

space_age::space_age(long long seconds) : seconds_(seconds) {}

long long space_age::seconds() const { return seconds_; }

double space_age::earth_years() const {
    return static_cast<double>(seconds_) / EARTH_YEAR_IN_SECONDS;
}

double space_age::mercury_years() const { return earth_years() / 0.2408467; }
double space_age::venus_years() const { return earth_years() / 0.61519726; }
double space_age::mars_years() const { return earth_years() / 1.8808158; }
double space_age::jupiter_years() const { return earth_years() / 11.862615; }
double space_age::saturn_years() const { return earth_years() / 29.447498; }
double space_age::uranus_years() const { return earth_years() / 84.016846; }
double space_age::neptune_years() const { return earth_years() / 164.79132; }

}  // namespace space_age
