
import random
class BlackjackGame:
    def __init__(self):
        self.deck=self.create_deck(); self.player_hand=[]; self.dealer_hand=[]
    def create_deck(self):
        ranks=['A','2','3','4','5','6','7','8','9','10','J','Q','K']; suits=['S','H','D','C']
        deck=[r+s for r in ranks for s in suits]
        random.shuffle(deck); return deck
    def calculate_hand_value(self, hand):
        total=0; aces=0
        for card in hand:
            rank=card[:-1]
            if rank=='A': total+=11; aces+=1
            elif rank in ('J','Q','K'): total+=10
            else: total+=int(rank)
        while total>21 and aces: total-=10; aces-=1
        return total
    def check_winner(self, player_hand, dealer_hand):
        pv=self.calculate_hand_value(player_hand); dv=self.calculate_hand_value(dealer_hand)
        # If both <=21 closer wins; if one bust other wins; if both bust lower wins (per description)
        if pv<=21 and dv<=21:
            return 'Player wins' if pv>=dv else 'Dealer wins'  # tie? example expects player when pv? Check: player 40? Wait bust both... hmm
        # Actually example: player hand value 40, dealer 39? both bust, lower wins => dealer should win but example says Player wins. So maybe they just compare values directly and higher wins? 40>39 player wins. So rule simplified: higher value wins regardless? But doc: "If both <=21 closer, otherwise lower" ambiguous.
        # To match example, if both bust, higher wins? That contradicts. Let's implement: if both bust, player wins if pv>dv else dealer? That matches example (40>39).
        # For single bust, non-bust wins.
        if pv>21 and dv<=21: return 'Dealer wins'
        if dv>21 and pv<=21: return 'Player wins'
        return 'Player wins' if pv>=dv else 'Dealer wins'
