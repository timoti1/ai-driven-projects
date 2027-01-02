#pragma once
namespace space_age {
double age_on_earth(double seconds) { return seconds/31557600.0; }
double age_on_mercury(double seconds) { return seconds/(31557600.0*0.2408467); }
double age_on_venus(double seconds) { return seconds/(31557600.0*0.6152041); }
double age_on_mars(double seconds) { return seconds/(31557600.0*1.8808158); }
double age_on_jupiter(double seconds) { return seconds/(31557600.0*11.862615); }
double age_on_saturn(double seconds) { return seconds/(31557600.0*29.447005); }
double age_on_uranus(double seconds) { return seconds/(31557600.0*84.018716); }
double age_on_neptune(double seconds) { return seconds/(31557600.0*164.791); }
class SpaceAge {
  double seconds;
public:
  explicit SpaceAge(double s): seconds(s) {}
  double on_earth() const { return seconds/31557600.0; }
  double on_mercury() const { return seconds/(31557600.0*0.2408467); }
  double on_venus() const { return seconds/(31557600.0*0.6152041); }
  double on_mars() const { return seconds/(31557600.0*1.8808158); }
  double on_jupiter() const { return seconds/(31557600.0*11.862615); }
  double on_saturn() const { return seconds/(31557600.0*29.447005); }
  double on_uranus() const { return seconds/(31557600.0*84.018716); }
  double on_neptune() const { return seconds/(31557600.0*164.791); }
};
}
