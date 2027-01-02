import random


class BlackjackGame:
    """
    This is a class representing a game of blackjack, which includes creating a deck, calculating the value of a hand, and determine the winner based on the hand values of the player and dealer.
    """

    def __init__(self):
        """
        Initialize the Blackjack Game with the attribute deck, player_hand and dealer_hand.
        """
        self.deck = self.create_deck()
        self.player_hand = []
        self.dealer_hand = []

    def create_deck(self):
        """
        Create a deck of 52 cards in random order, Jokers removed.
        Format: ['AS', '2S', ...]
        """
        suits = ['S', 'D', 'C', 'H']
        ranks = ['A', '2', '3', '4', '5', '6', '7', '8', '9', '10', 'J', 'Q', 'K']
        deck = [rank + suit for suit in suits for rank in ranks]
        random.shuffle(deck)
        return deck

    def calculate_hand_value(self, hand):
        """
        Calculate the value of the cards in hand according to blackjack rules.
        """
        value = 0
        aces = 0
        for card in hand:
            rank = card[:-1]
            if rank == 'A':
                aces += 1
                value += 11
            elif rank in ('J', 'Q', 'K', '10'):
                value += 10
            else:
                value += int(rank)
        while value > 21 and aces > 0:
            value -= 10
            aces -= 1
        return value

    def check_winner(self, player_hand, dealer_hand):
        """
        Determine the winner by comparing the hand values.
        """
        player_value = self.calculate_hand_value(player_hand)
        dealer_value = self.calculate_hand_value(dealer_hand)
        if player_value <= 21 and dealer_value <= 21:
            return 'Player wins' if player_value > dealer_value else 'Dealer wins'
        return 'Player wins' if player_value < dealer_value else 'Dealer wins'