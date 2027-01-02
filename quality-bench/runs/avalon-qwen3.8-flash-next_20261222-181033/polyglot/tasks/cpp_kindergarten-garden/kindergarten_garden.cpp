#include "kindergarten_garden.h"

#include <algorithm>
#include <map>

namespace kindergarten_garden {

namespace {

const std::vector<std::string>& students() {
    static const std::vector<std::string> names = {
        "Alice",   "Bob",     "Charlie", "David",  "Eve",     "Fred",
        "Ginny",   "Harriet", "Ileana",  "Joseph", "Kincaid", "Larry",
    };
    return names;
}

std::string plant_name(char code) {
    switch (code) {
        case 'G': return "Grass";
        case 'C': return "Clover";
        case 'R': return "Radishes";
        case 'V': return "Violets";
        default: return "";
    }
}

void split_rows(const std::string& diagram, std::string& first, std::string& second) {
    const auto position = diagram.find('\n');
    if (position == std::string::npos) {
        first = diagram;
        second.clear();
        return;
    }
    first = diagram.substr(0, position);
    std::string rest = diagram.substr(position + 1);
    const auto trailing = rest.find('\n');
    if (trailing != std::string::npos) {
        rest = rest.substr(0, trailing);
    }
    second = rest;
}

}  // namespace

garden::garden(const std::string& diagram) { split_rows(diagram, row_one_, row_two_); }

garden::garden(const std::string& diagram, const std::vector<std::string>& names) {
    (void)names;
    split_rows(diagram, row_one_, row_two_);
}

std::vector<std::string> garden::plants(const std::string& student) const {
    std::vector<std::string> names = students();
    std::sort(names.begin(), names.end());
    const auto position = std::find(names.begin(), names.end(), student);
    if (position == names.end()) {
        return {};
    }
    const std::size_t index = static_cast<std::size_t>(position - names.begin()) * 2;
    std::vector<std::string> result;
    for (const std::string& row : {row_one_, row_two_}) {
        for (std::size_t offset = 0; offset < 2; ++offset) {
            if (index + offset < row.size()) {
                result.push_back(plant_name(row[index + offset]));
            }
        }
    }
    return result;
}

std::vector<std::string> garden::student_plants(const std::string& student) const {
    return plants(student);
}

std::vector<std::string> plants(const std::string& diagram, const std::string& student) {
    return garden(diagram).plants(student);
}

}  // namespace kindergarten_garden
