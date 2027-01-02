#if !defined(BINARY_SEARCH_TREE_H)
#define BINARY_SEARCH_TREE_H

#include <vector>

namespace binary_search_tree {

class binary_tree {
   public:
    explicit binary_tree(int data);

    int data() const;
    const binary_tree* left() const;
    const binary_tree* right() const;
    void insert(int value);
    std::vector<int> to_vector() const;

   private:
    int data_;
    binary_tree* left_;
    binary_tree* right_;

    void collect(std::vector<int>& values) const;
};

}  // namespace binary_search_tree

#endif  // BINARY_SEARCH_TREE_H
