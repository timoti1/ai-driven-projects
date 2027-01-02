#pragma once
#include <vector>
namespace sublist {
enum class ListRelation { EQUAL, SUPERLIST, SUBLIST, UNEQUAL };
using Relationship = ListRelation;
using SublistRelation = ListRelation;
ListRelation compare(const std::vector<int>& first, const std::vector<int>& second);
ListRelation classify(const std::vector<int>& first, const std::vector<int>& second);
}
