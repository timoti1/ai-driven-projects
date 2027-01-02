#pragma once
#include <string>
namespace robot_name {
class Robot {
 public: Robot(); std::string name() const; void reset();
 private: std::string name_;
};
}