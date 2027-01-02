#if !defined(PHONE_NUMBER_H)
#define PHONE_NUMBER_H

#include <stdexcept>
#include <string>

namespace phone_number {

class PhoneNumber {
public:
  explicit PhoneNumber(const std::string& raw);

  const std::string& number() const { return _number; }
  std::string area_code() const { return _number.substr(0, 3); }
  std::string pretty() const;

private:
  std::string _number;
};

PhoneNumber clean(const std::string& raw);

}  // namespace phone_number

#endif // PHONE_NUMBER_H