#include "space_age.h"
namespace space_age {
static double age(int seconds, double period) { return seconds / 31557600.0 / period; }
double on_earth(int seconds) { return age(seconds, 1.0); }
double on_mercury(int seconds) { return age(seconds, 0.2408467); }
double on_venus(int seconds) { return age(seconds, 0.61519726); }
double on_mars(int seconds) { return age(seconds, 1.8808158); }
double on_jupiter(int seconds) { return age(seconds, 11.862615); }
double on_saturn(int seconds) { return age(seconds, 29.447498); }
double on_uranus(int seconds) { return age(seconds, 84.016846); }
double on_neptune(int seconds) { return age(seconds, 164.79132); }
}
