from itertools import permutations

COLORS = ["red", "blue", "green", "ivory", "yellow"]
NATIONS = ["Englishman", "Spaniard", "Ukrainian", "Norwegian", "Japanese"]
PETS = ["dog", "snail", "fox", "horse", "zebra"]
DRINKS = ["coffee", "tea", "milk", "orange juice", "water"]
HOBBIES = ["painter", "dancer", "reader", "football player", "chess player"]


def _solutions():
    out = []
    for colors in permutations(COLORS):
        if colors.index("green") != colors.index("ivory") + 1:
            continue
        for nations in permutations(NATIONS):
            norwegian = nations.index("Norwegian")
            if norwegian != 0:
                continue
            if abs(colors.index("blue") - norwegian) != 1:
                continue
            if colors[nations.index("Englishman")] != "red":
                continue
            for drinks in permutations(DRINKS):
                if drinks[2] != "milk":
                    continue
                if drinks[colors.index("green")] != "coffee":
                    continue
                if drinks[nations.index("Ukrainian")] != "tea":
                    continue
                for pets in permutations(PETS):
                    if pets[nations.index("Spaniard")] != "dog":
                        continue
                    for hobbies in permutations(HOBBIES):
                        if hobbies[nations.index("Japanese")] != "chess player":
                            continue
                        if hobbies[colors.index("yellow")] != "painter":
                            continue
                        if drinks[hobbies.index("football player")] != "orange juice":
                            continue
                        if abs(hobbies.index("reader") - pets.index("fox")) != 1:
                            continue
                        if abs(hobbies.index("painter") - pets.index("horse")) != 1:
                            continue
                        if pets.index("snail") != hobbies.index("dancer"):
                            continue
                        out.append((colors, nations, pets, drinks, hobbies))
    return out


def drinks_water():
    for colors, nations, pets, drinks, hobbies in _solutions():
        return nations[drinks.index("water")]
    return None


def owns_zebra():
    for colors, nations, pets, drinks, hobbies in _solutions():
        return nations[pets.index("zebra")]
    return None