#pragma once
#include <string>
namespace date_independent {
class Clock {
 public: Clock(int hour, int minute); std::string to_string() const; Clock add(int) const; Clock subtract(int) const; bool operator==(const Clock&) const;
 private: int minutes_;
};
}