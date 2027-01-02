#include "kindergarten_garden.h"

#include <algorithm>
#include <stdexcept>
#include <utility>

namespace kindergarten_garden {
namespace {

const char* names[] = {"Alice", "Bob", "Charlie", "David", "Eve", "Fred",
                       "Ginny", "Harriet", "Ileana", "Joseph", "Kincaid", "Larry"};

void validate(const std::vector<std::string>& diagram) {
  if (diagram.size() != 2) throw std::invalid_argument("Garden must have two rows");
  for (const auto& row : diagram) {
    if (row.size() != 24) throw std::invalid_argument("Garden rows must have 24 cups");
    if (row.find_first_not_of("GCRV") != std::string::npos) {
      throw std::invalid_argument("Invalid plant");
    }
  }
}

int child_index(const std::string& child) {
  for (int index = 0; index < 12; ++index) {
    if (child == names[index]) return index;
  }
  throw std::invalid_argument("Unknown child");
}

}  // namespace

Garden::Garden(std::vector<std::string> diagram) : diagram_(std::move(diagram)) {
  validate(diagram_);
}

std::vector<char> Garden::get_plants(const std::string& child) const {
  const int index = child_index(child);
  std::vector<char> result;
  for (const auto& row : diagram_) {
    result.push_back(row[index * 2]);
    result.push_back(row[index * 2 + 1]);
  }
  return result;
}

std::vector<char> Garden::plants(const std::string& child) const { return get_plants(child); }

std::vector<char> get_plants(const std::string& child, const std::vector<std::string>& diagram) {
  return Garden(diagram).get_plants(child);
}

std::vector<char> plants(const std::string& child, const std::vector<std::string>& diagram) {
  return get_plants(child, diagram);
}

std::vector<Child> children(const std::vector<std::string>& diagram) {
  Garden garden(diagram);
  std::vector<Child> result;
  for (const char* name : names) result.push_back({name, garden.get_plants(name)});
  return result;
}

}  // namespace kindergarten_garden
