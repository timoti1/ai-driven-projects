#pragma once
#include <map>
#include <string>
#include <vector>
namespace parallel_letter_frequency {
std::map<char,int> letter_frequency(const std::vector<std::string>&);
}