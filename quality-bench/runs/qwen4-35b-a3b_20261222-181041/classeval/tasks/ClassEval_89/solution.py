import random


class TwentyFourPointGame:
    """
    This is a game of twenty-four points, which provides to generate four numbers and check whether player's expression is equal to 24.
    """

    def __init__(self) -> None:
        self.nums = []

    def _generate_cards(self):
        """
        Generate random numbers between 1 and 9 for the cards.
        """
        self.nums = [random.randint(1, 9) for _ in range(4)]

    def get_my_cards(self):
        """
        Get a list of four random numbers between 1 and 9.
        """
        self._generate_cards()
        return self.nums

    def answer(self, expression):
        """
        Check if a given mathematical expression evaluates to 24.
        """
        try:
            value = eval(expression)
        except Exception:
            return False
        return abs(value - 24) < 1e-9

    def evaluate_expression(self, expression):
        """
        Evaluate a mathematical expression and check if the result is 24.
        """
        return self.answer(expression)