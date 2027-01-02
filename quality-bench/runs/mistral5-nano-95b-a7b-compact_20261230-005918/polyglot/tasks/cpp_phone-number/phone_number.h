#if !defined(PHONE_NUMBER_H)
#define PHONE_NUMBER_H

#include <string>

namespace phone_number {

std::string clean(const std::string& phone_number);
std::string clean_phone_number(const std::string& phone_number);

}  // namespace phone_number

#endif  // PHONE_NUMBER_H
