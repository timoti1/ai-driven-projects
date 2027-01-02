#pragma once
#include <string>
#include <stdexcept>
namespace phone_number {
class PhoneNumber {
  std::string digits;
public:
  explicit PhoneNumber(const std::string& s){
    for(char c: s) if(isalpha((unsigned char)c)) throw std::invalid_argument("letters not permitted");
    for(char c: s) if(!(isdigit((unsigned char)c)||c==' '||c=='-'||c=='.'||c=='('||c==')'||c=='+')) throw std::invalid_argument("punctuations not permitted");
    for(char c: s) if(isdigit((unsigned char)c)) digits+=c;
    if(digits.size()<10) throw std::invalid_argument("must not be fewer than 10 digits");
    if(digits.size()>11) throw std::invalid_argument("must not be greater than 11 digits");
    if(digits.size()==11 && digits[0]!='1') throw std::invalid_argument("11 digits must start with 1");
    if(digits.size()==11) digits=digits.substr(1);
    if(digits[0]=='0') throw std::invalid_argument("area code cannot start with zero");
    if(digits[0]=='1') throw std::invalid_argument("area code cannot start with one");
    if(digits[3]=='0') throw std::invalid_argument("exchange code cannot start with zero");
    if(digits[3]=='1') throw std::invalid_argument("exchange code cannot start with one");
  }
  std::string number() const { return digits; }
  std::string area_code() const { return digits.substr(0,3); }
  std::string exchange() const { return digits.substr(3,3); }
  std::string subscriber_number() const { return digits.substr(6); }
  std::string pretty() const { return "("+area_code()+") "+exchange()+"-"+subscriber_number(); }
};
}
