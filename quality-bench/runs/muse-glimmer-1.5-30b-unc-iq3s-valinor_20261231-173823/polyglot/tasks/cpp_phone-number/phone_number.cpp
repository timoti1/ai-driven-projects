#include "phone_number.h"
namespace phone_number {
PhoneNumber::PhoneNumber(const std::string& s){ for(char c:s) if(c>='0'&&c<='9') digits_+=c; if(digits_.size()==11&&digits_[0]=='1') digits_=digits_.substr(1); if(digits_.size()!=10) throw std::domain_error("invalid"); }
std::string PhoneNumber::number() const { return digits_; }
}