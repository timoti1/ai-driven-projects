import random


class BlackjackGame:
    def __init__(self):
        self.deck = self.create_deck()
        self.player_hand = []
        self.dealer_hand = []

    def create_deck(self):
        ranks = ['A', '2', '3', '4', '5', '6', '7', '8', '9', '10', 'J', 'Q', 'K']
        suits = ['S', 'H', 'D', 'C']
        deck = [rank + suit for suit in suits for rank in ranks]
        random.shuffle(deck)
        return deck

    def calculate_hand_value(self, hand):
        value = 0
        aces = 0
        for card in hand:
            rank = card[:-1]
            if rank == 'A':
                value += 11
                aces += 1
            elif rank in ('J', 'Q', 'K'):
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
        if player_value <= 21 and dealer_value <= 21:
            return 'Player wins' if player_value > dealer_value else 'Dealer wins'
        if player_value > 21 and dealer_value <= 21:
            return 'Dealer wins'
        if player_value <= 21 and dealer_value > 21:
            return 'Player wins'
        return 'Player wins' if player_value < dealer_value else 'Dealer wins'
