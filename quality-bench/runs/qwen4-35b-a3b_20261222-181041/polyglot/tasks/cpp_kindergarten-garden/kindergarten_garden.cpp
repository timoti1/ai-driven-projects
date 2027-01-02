#include "kindergarten_garden.h"

#include <stdexcept>

namespace kindergarten_garden {

namespace {
std::vector<std::string> children() {
  return {"alice", "bob", "charlie", "david", "eve", "fred",
          "ginny", "harriet", "ileana", "joseph", "kincaid", "larry"};
}

Plant to_plant(char c) {
  switch (c) {
    case 'G': return Plant::Grass;
    case 'C': return Plant::Clover;
    case 'R': return Plant::Radishes;
    case 'V': return Plant::Violets;
    default: throw std::invalid_argument(std::string(1, c));
  }
}
}  // namespace

std::map<std::string, std::vector<Plant>> plants(const std::string& diagram) {
  std::vector<std::string> kids = children();
  std::map<std::string, std::vector<Plant>> result;
  int row = 0;
  int col = 0;
  std::string name;
  std::vector<Plant> pots;
  for (char c : diagram) {
    if (c == '\n') {
      row++;
      col = 0;
      continue;
    }
    if (c == ' ') continue;
    if (row > 1) continue;
    int child = row * 6 + col / 2;
    if (child >= static_cast<int>(kids.size())) continue;
    if (name != kids[child]) {
      if (!name.empty()) result[name] = pots;
      name = kids[child];
      pots.clear();
    }
    pots.push_back(to_plant(c));
    col += 2;
  }
  if (!name.empty()) result[name] = pots;
  return result;
}

std::vector<Plant> garden(const std::string& diagram, const std::string& student) {
  std::string lower = student;
  for (char& c : lower) c = static_cast<char>(std::tolower(static_cast<unsigned char>(c)));
  auto all = plants(diagram);
  auto it = all.find(lower);
  if (it == all.end()) throw std::invalid_argument("unknown child: " + student);
  return it->second;
}

}  // namespace kindergarten_garden