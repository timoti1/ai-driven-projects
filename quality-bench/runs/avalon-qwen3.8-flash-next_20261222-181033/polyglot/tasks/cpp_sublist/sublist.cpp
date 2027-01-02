#include "sublist.h"

namespace sublist {

namespace {

bool contains(const std::vector<int>& container, const std::vector<int>& candidate) {
    if (candidate.empty()) {
        return true;
    }
    if (candidate.size() > container.size()) {
        return false;
    }
    for (std::size_t start = 0; start + candidate.size() <= container.size(); ++start) {
        bool matches = true;
        for (std::size_t offset = 0; offset < candidate.size(); ++offset) {
            if (container[start + offset] != candidate[offset]) {
                matches = false;
                break;
            }
        }
        if (matches) {
            return true;
        }
    }
    return false;
}

}  // namespace

List_comparison list_comparison(const std::vector<int>& left,
                                const std::vector<int>& right) {
    if (left == right) {
        return List_comparison::equal;
    }
    if (contains(right, left)) {
        return List_comparison::sublist;
    }
    if (contains(left, right)) {
        return List_comparison::superlist;
    }
    return List_comparison::unequal;
}

List_comparison comparison(const std::vector<int>& left, const std::vector<int>& right) {
    return list_comparison(left, right);
}

}  // namespace sublist
