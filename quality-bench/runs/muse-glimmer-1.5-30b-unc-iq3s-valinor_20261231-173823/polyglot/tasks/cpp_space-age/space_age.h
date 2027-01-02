#pragma once
#include <string>
namespace space_age {
class SpaceAge {
 public: explicit SpaceAge(int); double on_earth() const; double on_mercury() const; double on_venus() const; double on_mars() const; double on_jupiter() const; double on_saturn() const; double on_uranus() const; double on_neptune() const;
 private: int seconds_;
};
}