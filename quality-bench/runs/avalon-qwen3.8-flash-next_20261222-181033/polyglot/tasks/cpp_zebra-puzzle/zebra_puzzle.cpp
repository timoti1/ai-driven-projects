#include "zebra_puzzle.h"

#include <algorithm>
#include <array>
#include <vector>

namespace zebra_puzzle {

namespace {

std::vector<int> permutations() {
    std::vector<int> order = {0, 1, 2, 3, 4};
    return order;
}

bool adjacent(int a, int b) { return std::abs(a - b) == 1; }

Solution search() {
    std::vector<int> nationality = permutations();
    do {
        if (nationality[0] != 3) continue;  // the Norwegian lives in the first house
        std::vector<int> color = permutations();
        do {
            const int green = std::find(color.begin(), color.end(), 1) - color.begin();
            const int ivory = std::find(color.begin(), color.end(), 2) - color.begin();
            if (green != ivory + 1) continue;
            if (std::find(color.begin(), color.end(), 0) - color.begin() !=
                std::find(nationality.begin(), nationality.end(), 0) - nationality.begin())
                continue;  // the Englishman lives in the red house
            if (!adjacent(0, std::find(color.begin(), color.end(), 4) - color.begin()))
                continue;  // the Norwegian lives next to the blue house
            std::vector<int> drink = permutations();
            do {
                if (drink[2] != 2) continue;  // milk is in the middle house
                if (std::find(drink.begin(), drink.end(), 0) - drink.begin() != green)
                    continue;  // coffee in the green house
                if (std::find(drink.begin(), drink.end(), 1) - drink.begin() !=
                    std::find(nationality.begin(), nationality.end(), 2) - nationality.begin())
                    continue;  // the Ukrainian drinks tea
                std::vector<int> smoke = permutations();
                do {
                    if (std::find(smoke.begin(), smoke.end(), 1) - smoke.begin() !=
                        std::find(color.begin(), color.end(), 3) - color.begin())
                        continue;  // Kools in the yellow house
                    if (std::find(smoke.begin(), smoke.end(), 4) - smoke.begin() !=
                        std::find(nationality.begin(), nationality.end(), 4) - nationality.begin())
                        continue;  // the Japanese smokes Parliaments
                    if (std::find(smoke.begin(), smoke.end(), 3) - smoke.begin() !=
                        std::find(drink.begin(), drink.end(), 3) - drink.begin())
                        continue;  // Lucky Strike drinkers drink orange juice
                    std::vector<int> pet = permutations();
                    do {
                        if (std::find(pet.begin(), pet.end(), 0) - pet.begin() !=
                            std::find(nationality.begin(), nationality.end(), 1) -
                                nationality.begin())
                            continue;  // the Spaniard keeps the dog
                        if (std::find(pet.begin(), pet.end(), 1) - pet.begin() !=
                            std::find(smoke.begin(), smoke.end(), 0) - smoke.begin())
                            continue;  // the Old Gold smoker keeps snails
                        if (!adjacent(std::find(pet.begin(), pet.end(), 2) - pet.begin(),
                                      std::find(smoke.begin(), smoke.end(), 2) - smoke.begin()))
                            continue;  // fox next to Chesterfields
                        if (!adjacent(std::find(pet.begin(), pet.end(), 3) - pet.begin(),
                                      std::find(smoke.begin(), smoke.end(), 1) - smoke.begin()))
                            continue;  // horse next to Kools

                        const std::vector<std::string> names = {
                            "Englishman", "Spaniard", "Ukrainian", "Norwegian", "Japanese"};
                        Solution result;
                        result.drinksWater =
                            names[nationality[std::find(drink.begin(), drink.end(), 4) -
                                              drink.begin()]];
                        result.ownsZebra =
                            names[nationality[std::find(pet.begin(), pet.end(), 4) -
                                              pet.begin()]];
                        return result;
                    } while (std::next_permutation(pet.begin(), pet.end()));
                } while (std::next_permutation(smoke.begin(), smoke.end()));
            } while (std::next_permutation(drink.begin(), drink.end()));
        } while (std::next_permutation(color.begin(), color.end()));
    } while (std::next_permutation(nationality.begin(), nationality.end()));

    return Solution{"", ""};
}

}  // namespace

Solution solve() {
    static const Solution result = search();
    return result;
}

Solution solution() { return solve(); }

}  // namespace zebra_puzzle
