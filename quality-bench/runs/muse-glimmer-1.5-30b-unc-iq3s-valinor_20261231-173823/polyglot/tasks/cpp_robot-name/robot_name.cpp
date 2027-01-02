#include "robot_name.h"
#include <cstdlib>
namespace robot_name {
static std::string make_name(){ std::string s; s+=char('A'+rand()%26); s+=char('A'+rand()%26); s+=char('0'+rand()%10); s+=char('0'+rand()%10); s+=char('0'+rand()%10); return s; }
Robot::Robot():name_(make_name()){}
std::string Robot::name() const { return name_; }
void Robot::reset(){ name_=make_name(); }
}