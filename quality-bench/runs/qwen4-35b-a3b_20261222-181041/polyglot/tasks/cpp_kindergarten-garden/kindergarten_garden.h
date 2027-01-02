#pragma once

#include <map>
#include <string>
#include <vector>

namespace kindergarten_garden {

enum class Plant { Grass = 0, Clover = 1, Radishes = 2, Violets = 3 };

std::map<std::string, std::vector<Plant>> plants(const std::string& diagram);

std::vector<Plant> garden(const std::string& diagram, const std::string& student);

}  // namespace kindergarten_garden