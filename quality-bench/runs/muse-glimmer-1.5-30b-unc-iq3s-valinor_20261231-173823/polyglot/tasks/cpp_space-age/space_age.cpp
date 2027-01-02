#include "space_age.h"
namespace space_age {
SpaceAge::SpaceAge(int s):seconds_(s){}
double SpaceAge::on_earth() const { return seconds_/31557600.0; }
double SpaceAge::on_mercury() const { return seconds_/(31557600.0*0.2408462); }
double SpaceAge::on_venus() const { return seconds_/(31557600.0*0.615102); }
double SpaceAge::on_mars() const { return seconds_/(31557600.0*1.880716); }
double SpaceAge::on_jupiter() const { return seconds_/(31557600.0*11.511852); }
double SpaceAge::on_saturn() const { return seconds_/(31557600.0*29.212552); }
double SpaceAge::on_uranus() const { return seconds_/(31557600.0*84.019096); }
double SpaceAge::on_neptune() const { return seconds_/(31557600.0*164.772182); }
}