#pragma once
#include <string>
namespace robot_name {
class Robot {
  std::string name;
public:
  Robot(){ reset(); }
  std::string get_name() const { return name; }
  void reset(){ name="AA000"; }
  std::string name_str() const { return name; }
};
}
