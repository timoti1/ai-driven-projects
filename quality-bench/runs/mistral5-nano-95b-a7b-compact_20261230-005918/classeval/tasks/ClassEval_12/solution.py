import random


class BlackjackGame:
    """A blackjack deck, hand evaluator, and winner checker."""

    def __init__(self):
        self.deck = self.create_deck()
        self.player_hand = []
        self.dealer_hand = []

    def create_deck(self):
        suits = ["S", "H", "D", "C"]
        ranks = ["A"] + [str(number) for number in range(2, 11)] + ["J", "Q", "K"]
        deck = [rank + suit for suit in suits for rank in ranks]
        random.shuffle(deck)
        return deck

    def calculate_hand_value(self, hand):
        value = 0
        aces = 0
        for card in hand:
            rank = str(card)[:-1]
            if rank == "A":
                value += 11
                aces += 1
            elif rank in ("J", "Q", "K"):
                value += 10
            else:
                value += int(rank)
        while value > 21 and aces:
            value -= 10
            aces -= 1
        return value

    def check_winner(self, player_hand, dealer_hand):
        player_value = self.calculate_hand_value(player_hand)
        dealer_value = self.calculate_hand_value(dealer_hand)
        player_busted = player_value > 21
        dealer_busted = dealer_value > 21
        if player_busted and not dealer_busted:
            return "Dealer wins"
        if dealer_busted and not player_busted:
            return "Player wins"
        if player_busted and dealer_busted:
            return "Player wins" if player_value < dealer_value else "Dealer wins"
        if abs(21 - player_value) <= abs(21 - dealer_value):
            return "Player wins"
        return "Dealer wins"
