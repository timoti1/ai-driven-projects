import random
class BlackjackGame:
    def __init__(self):
        self.deck=self.create_deck(); self.player_hand=[]; self.dealer_hand=[]
    def create_deck(self):
        suits=['S','H','C','D']; ranks=['A','2','3','4','5','6','7','8','9','10','J','Q','K']
        deck=[r+s for s in suits for r in ranks]; random.shuffle(deck); return deck
    def calculate_hand_value(self, hand):
        total=0; aces=0
        for c in hand:
            rank=c[:-1]
            if rank in ('J','Q','K'): total+=10
            elif rank=='A': total+=11; aces+=1
            else: total+=int(rank)
        while total>21 and aces: total-=10; aces-=1
        return total
    def check_winner(self, player_hand, dealer_hand):
        p=self.calculate_hand_value(player_hand); d=self.calculate_hand_value(dealer_hand)
        if p<=21 and d<=21: return 'Player wins' if p>=d else 'Dealer wins'
        if p>21 and d>21: return 'Player wins' if p<d else 'Dealer wins'
        if p>21: return 'Dealer wins'
        return 'Player wins'
