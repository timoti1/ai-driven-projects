#if !defined(ROBOT_NAME_H)
#define ROBOT_NAME_H
#include <string>
namespace robot_name {
class Robot {
 public:
  Robot();
  std::string name();
  void reset();
 private:
  std::string name_;
};
}
#endif
