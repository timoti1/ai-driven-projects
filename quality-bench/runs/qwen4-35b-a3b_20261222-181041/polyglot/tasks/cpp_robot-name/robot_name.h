#if !defined(ROBOT_NAME_H)
#define ROBOT_NAME_H

#include <string>

namespace robot_name {

class Robot {
public:
  Robot();

  const std::string& name() const;
  void reset();

  static void release();

private:
  mutable std::string _name;
  static std::string generate_name();
};

}  // namespace robot_name

#endif // ROBOT_NAME_H