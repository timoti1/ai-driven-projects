#if !defined(SPACE_AGE_H)
#define SPACE_AGE_H

#include <cstdint>
#include <map>
#include <string>

namespace space_age {

enum class Planet {
  Mercury,
  Venus,
  Earth,
  Mars,
  Jupiter,
  Saturn,
  Uranus,
  Neptune
};

class SpaceAge {
public:
  explicit SpaceAge(int64_t seconds);

  int64_t seconds() const { return _seconds; }

  double age_on(Planet planet) const;

  double on_earth() const;
  double on_mercury() const;
  double on_venus() const;
  double on_mars() const;
  double on_jupiter() const;
  double on_saturn() const;
  double on_uranus() const;
  double on_neptune() const;

private:
  int64_t _seconds;

  static double orbital_period(Planet planet);
};

}  // namespace space_age

#endif // SPACE_AGE_H