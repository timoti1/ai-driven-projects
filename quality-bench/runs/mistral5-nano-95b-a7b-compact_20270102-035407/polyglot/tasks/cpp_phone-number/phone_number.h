#if !defined(PHONE_NUMBER_H)
#define PHONE_NUMBER_H
#include <string>
namespace phone_number {
class PhoneNumber {
 public:
  explicit PhoneNumber(const std::string& number);
  std::string number() const;
 private:
  std::string number_;
};
std::string clean_number(const std::string& number);
}
#endif
