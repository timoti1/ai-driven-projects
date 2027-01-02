#include "kindergarten_garden.h"
#include <algorithm>
#include <stdexcept>
namespace kindergarten_garden {
KindergartenGarden::KindergartenGarden(const std::string& diagram) : diagram_(diagram) {}
std::vector<std::string> KindergartenGarden::plants(const std::string& child) const {
  const std::vector<std::string> names = {"Alice","Bob","Charlie","David","Eve","Fred","Ginny","Harriet","Ileana","Joseph","Kincaid","Larry"};
  auto it = std::find(names.begin(), names.end(), child);
  if (it == names.end()) throw std::invalid_argument("unknown child");
  int index = static_cast<int>(it - names.begin());
  std::string rows;
  for (char c : diagram_) if (c == 'G' || c == 'C' || c == 'R' || c == 'V') rows += c;
  if (rows.size() < 48) throw std::invalid_argument("invalid garden diagram");
  const std::string row1 = rows.substr(0, 24), row2 = rows.substr(24, 24);
  std::vector<std::string> result;
  for (char plant : {row1[index * 2], row1[index * 2 + 1], row2[index * 2], row2[index * 2 + 1]}) {
    if (plant == 'G') result.push_back("Grass");
    else if (plant == 'C') result.push_back("Clover");
    else if (plant == 'R') result.push_back("Radish");
    else result.push_back("Violet");
  }
  return result;
}
std::vector<std::string> plants(const std::string& diagram, const std::string& child) { return KindergartenGarden(diagram).plants(child); }
}
