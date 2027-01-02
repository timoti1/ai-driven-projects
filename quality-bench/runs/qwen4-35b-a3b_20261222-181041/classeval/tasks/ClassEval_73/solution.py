class RPGCharacter:
    """
    The class represents a role-playing game character, which allows to attack other characters, heal, gain experience, level up, and check if the character is alive.
    """

    def __init__(self, name, hp, attack_power, defense, level=1):
        """
        Initialize an RPG character object.
        """
        self.name = name
        self.hp = hp
        self.attack_power = attack_power
        self.defense = defense
        self.level = level
        self.exp = 0

    def attack(self, other_character):
        """
        Attack another character. The damage is offset by the defense value.
        """
        damage = self.attack_power - other_character.defense
        if damage < 0:
            damage = 0
        other_character.hp = max(0, other_character.hp - damage)

    def heal(self):
        """
        Heal the character with 10 hp, up to a maximum of 100.
        """
        self.hp = min(100, self.hp + 10)
        return self.hp

    def gain_exp(self, amount):
        """
        Gain experience points and level up when the exp reaches
        100 times the current level, carrying overflow experience.
        """
        self.exp += amount
        while self.exp >= 100 * self.level and self.level < 100:
            overflow = self.exp - 100 * self.level
            self.level_up()
            self.exp = overflow

    def level_up(self):
        """
        Level up the character: reset experience, increase hp by 20,
        attack power and defense by 5. Max level is 100.
        """
        if self.level < 100:
            self.level += 1
        self.exp = 0
        self.hp += 20
        self.attack_power += 5
        self.defense += 5
        return self.level, self.hp, self.attack_power, self.defense

    def is_alive(self):
        """
        Check if the character is alive.
        """
        return self.hp > 0