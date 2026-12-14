import tkinter as tk
from tkinter import messagebox

# --- Card and Game Logic (Separated from GUI) ---

SUITS = ['♠', '♥', '♦', '♣']
RANKS = ['A', '2', '3', '4', '5', '6', '7', '8', '9', '10', 'J', 'Q', 'K']

class Card:
    def __init__(self, suit, rank):
        self.suit = suit
        self.rank = rank
        self.face_up = False

    @property
    def color(self):
        return 'red' if self.suit in ['♥', '♦'] else 'black'

    @property
    def value(self):
        return RANKS.index(self.rank) + 1 # A=1, K=13

    def __repr__(self):
        return f"{self.rank}{self.suit}"

class KlondikeGame:
    def __init__(self):
        self.reset()

    def reset(self):
        deck = [Card(s, r) for s in SUITS for r in RANKS]
        
        # Shuffle
        import random
        random.shuffle(deck)
        
        self.stock = []
        self.waste = []
        self.foundations = [[] for _ in range(4)] # 0:Spades, 1:Hearts, etc.
        self.tableau = [[] for _ in range(7)]
        
        # Deal tableau
        for i in range(7):
            for j in range(i + 1):
                card = deck.pop()
                if j == i:
                    card.face_up = True
                self.tableau[i].append(card)
                
        # Remaining to stock
        self.stock = deck

    def draw_from_stock(self):
        if not self.stock:
            if not self.waste:
                return False
            # Reset waste to stock
            self.stock = list(reversed(self.waste))
            for card in self.stock:
                card.face_up = False
            self.waste = []
        else:
            card = self.stock.pop()
            card.face_up = True
            self.waste.append(card)
        return True

    def can_move_to_foundation(self, card):
        # Card must be the top card of its current pile (checked by caller usually, 
        # but here we check if it fits a foundation)
        # We need to know which foundation. Usually auto-moves try all.
        for i in range(4):
            f_pile = self.foundations[i]
            if not f_pile:
                if card.value == 1: # Ace
                    return True
            else:
                top_card = f_pile[-1]
                if card.suit == top_card.suit and card.value == top_card.value + 1:
                    return True
        return False

    def can_move_to_tableau(self, moving_cards, target_pile):
        if not moving_cards:
            return False
            
        first_moving = moving_cards[0]
        
        if not target_pile:
            # Empty pile: Only King allowed
            return first_moving.rank == 'K'
        else:
            target_card = target_pile[-1]
            # Must be face up to stack on
            if not target_card.face_up:
                return False
            
            # Check color difference and rank sequence
            # Red on Black, Black on Red. Rank must be one less.
            is_red_diff = (first_moving.color != target_card.color)
            is_rank_ok = (first_moving.value == target_card.value - 1)
            
            return is_red_diff and is_rank_ok

    def move_cards(self, source_type, source_idx, start_card_idx, dest_type, dest_idx):
        # This function assumes validity has been checked or we validate here.
        # For simplicity in this GUI implementation, we'll trust the UI logic mostly 
        # but re-validate critical rules if needed.
        
        # Extract cards
        if source_type == 'tableau':
            pile = self.tableau[source_idx]
            moving_cards = pile[start_card_idx:]
            del pile[start_card_idx:]
            # Flip new top card if exists and is face down
            if pile and not pile[-1].face_up:
                pile[-1].face_up = True
                
        elif source_type == 'waste':
            moving_cards = [self.waste.pop()]
            
        elif source_type == 'foundation':
            moving_cards = [self.foundations[source_idx].pop()]

        # Place cards
        if dest_type == 'tableau':
            self.tableau[dest_idx].extend(moving_cards)
        elif dest_type == 'foundation':
            # Should be only one card
            if len(moving_cards) == 1:
                self.foundations[dest_idx].append(moving_cards[0])
            else:
                # Error handling: put back? For now assume valid move logic in GUI
                pass 
                
        return True

    def check_win(self):
        return all(len(f) == 13 for f in self.foundations)

# --- GUI Implementation ---

class KlondikeGUI(tk.Tk):
    # Constants for layout
    CARD_W = 80
    CARD_H = 110
    MARGIN_X = 20
    MARGIN_Y = 20
    STACK_OFFSET_DOWN = 30 # Vertical offset for stacked cards in tableau
    
    def __init__(self):
        super().__init__()
        self.title("Klondike Solitaire")
        
        self.game = KlondikeGame()
        self.move_count = 0
        
        # Selection state: (type, pile_index, card_index)
        # type: 'tableau', 'waste', 'foundation'
        self.selected_info = None 
        
        self.setup_ui()
        self.render()

    def setup_ui(self):
        # Top Frame for controls
        control_frame = tk.Frame(self)
        control_frame.pack(side=tk.TOP, fill=tk.X, padx=5, pady=5)
        
        self.lbl_moves = tk.Label(control_frame, text="Moves: 0")
        self.lbl_moves.pack(side=tk.LEFT, padx=10)
        
        btn_restart = tk.Button(control_frame, text="Restart", command=self.restart_game)
        btn_restart.pack(side=tk.LEFT, padx=10)
        
        # Canvas for game board
        # Width: 7 columns * (CARD_W + MARGIN_X)
        # Height: Stock/Waste area + Tableau area
        width = 7 * (self.CARD_W + self.MARGIN_X) + self.MARGIN_X
        height = 150 + (7 * self.STACK_OFFSET_DOWN) + (self.CARD_H * 4) + 200 # Estimation
        
        self.canvas = tk.Canvas(self, width=width, height=height, bg="green3", highlightthickness=0)
        self.canvas.pack(fill=tk.BOTH, expand=True)
        
        # Bindings
        self.canvas.bind("<Button-1>", self.on_click)
        self.canvas.bind("<Double-Button-1>", self.on_double_click)

    def restart_game(self):
        self.game.reset()
        self.move_count = 0
        self.selected_info = None
        self.update_moves_label()
        self.render()

    def update_moves_label(self):
        self.lbl_moves.config(text=f"Moves: {self.move_count}")

    def get_card_pos(self, area, index=0):
        # Calculate x,y for top-left of card
        # Areas: 'stock', 'waste', 'foundation_i', 'tableau_i'
        
        if area == 'stock':
            return self.MARGIN_X, self.MARGIN_Y
        elif area == 'waste':
            return self.MARGIN_X + self.CARD_W + self.MARGIN_X, self.MARGIN_Y
        elif area.startswith('foundation'):
            idx = int(area.split('_')[1])
            # Foundations usually aligned with Tableau or Waste? 
            # Standard: Stock, Waste, (Gap), Found 1, 2, 3, 4
            x = self.MARGIN_X + 3*(self.CARD_W + self.MARGIN_X) + idx * (self.CARD_W + self.MARGIN_X)
            return x, self.MARGIN_Y
            
        elif area.startswith('tableau'):
            idx = int(area.split('_')[1])
            x = self.MARGIN_X + idx * (self.CARD_W + self.MARGIN_X)
            y = 200 # Start Y for tableau
            return x, y
            
        return 0,0

    def draw_card(self, canvas, card, x, y, is_selected=False):
        if not card or not card.face_up:
            # Back of card
            color = "#00008B" # Dark Blue
            outline = "black"
            rect_id = canvas.create_rectangle(x, y, x+self.CARD_W, y+self.CARD_H, fill=color, outline=outline, width=2)
            # Pattern on back could be added here
        else:
            # Face up
            bg = "white"
            fg = card.color
            
            # Selection highlight
            if is_selected:
                outline_color = "yellow"
                width = 4
            else:
                outline_color = "black"
                width = 1
                
            rect_id = canvas.create_rectangle(x, y, x+self.CARD_W, y+self.CARD_H, fill=bg, outline=outline_color, width=width)
            
            # Rank and Suit
            # Top left
            canvas.create_text(x+5, y+5, text=f"{card.rank}\n{card.suit}", anchor=tk.NW, fill=fg, font=("Helvetica", 10, "bold"))
            # Center (Large suit)
            canvas.create_text(x+self.CARD_W/2, y+self.CARD_H/2, text=card.suit, fill=fg, font=("Helvetica", 24))
            # Bottom right (inverted) - optional for simplicity, skipping for now
            
        return rect_id

    def render(self):
        self.canvas.delete("all")
        
        # Draw Stock
        sx, sy = self.get_card_pos('stock')
        if self.game.stock:
            self.draw_card(self.canvas, None, sx, sy) # Back
        else:
            # Empty stock placeholder (Recycle icon or empty rect)
            self.canvas.create_rectangle(sx, sy, sx+self.CARD_W, sy+self.CARD_H, outline="white", dash=(4, 2))
            self.canvas.create_text(sx+self.CARD_W/2, sy+self.CARD_H/2, text="↺", fill="white", font=("Arial", 20))

        # Draw Waste
        wx, wy = self.get_card_pos('waste')
        if self.game.waste:
            top_card = self.game.waste[-1]
            is_sel = (self.selected_info == ('waste', -1, -1)) # Special index for waste top
            self.draw_card(self.canvas, top_card, wx, wy, is_sel)
        else:
            self.canvas.create_rectangle(wx, wy, wx+self.CARD_W, wy+self.CARD_H, outline="white", dash=(4, 2))

        # Draw Foundations
        for i in range(4):
            fx, fy = self.get_card_pos(f'foundation_{i}')
            pile = self.game.foundations[i]
            if pile:
                is_sel = (self.selected_info == ('foundation', i, -1))
                self.draw_card(self.canvas, pile[-1], fx, fy, is_sel)
            else:
                # Draw Suit placeholder
                suit_char = SUITS[i]
                self.canvas.create_rectangle(fx, fy, fx+self.CARD_W, fy+self.CARD_H, outline="white", dash=(4, 2))
                self.canvas.create_text(fx+self.CARD_W/2, fy+self.CARD_H/2, text=suit_char, fill="dark green", font=("Arial", 30))

        # Draw Tableau
        for i in range(7):
            tx, ty = self.get_card_pos(f'tableau_{i}')
            pile = self.game.tableau[i]
            
            if not pile:
                self.canvas.create_rectangle(tx, ty, tx+self.CARD_W, ty+self.CARD_H, outline="white", dash=(4, 2))
            else:
                curr_y = ty
                for idx, card in enumerate(pile):
                    is_sel = False
                    if self.selected_info and self.selected_info[0] == 'tableau' and self.selected_info[1] == i:
                        if idx >= self.selected_info[2]:
                            is_sel = True
                    
                    self.draw_card(self.canvas, card, tx, curr_y, is_sel)
                    curr_y += self.STACK_OFFSET_DOWN

    def on_click(self, event):
        x, y = event.x, event.y
        
        # 1. Identify what was clicked
        clicked_item = self.get_clicked_area(x, y)
        
        if not clicked_item:
            self.selected_info = None
            self.render()
            return

        area_type, idx, card_idx = clicked_item
        
        # 2. Handle Click Logic
        
        # If clicking Stock
        if area_type == 'stock':
            self.game.draw_from_stock()
            self.move_count += 1
            self.selected_info = None
            self.update_moves_label()
            self.render()
            return

        # If nothing selected yet, try to select a card
        if not self.selected_info:
            if area_type == 'waste':
                self.selected_info = ('waste', -1, -1)
            elif area_type == 'tableau':
                # Can only select face up cards
                pile = self.game.tableau[idx]
                card = pile[card_idx]
                if card.face_up:
                    self.selected_info = ('tableau', idx, card_idx)
            elif area_type == 'foundation':
                # Can select top card of foundation to move back to tableau (optional rule, usually allowed in solitaire variants)
                if self.game.foundations[idx]:
                    self.selected_info = ('foundation', idx, -1)
            
            self.render()
            return

        # If something IS selected, try to move it to the clicked destination
        else:
            # Clicking the selected card again cancels the selection
            if (area_type, idx, card_idx) == self.selected_info:
                self.selected_info = None
                self.render()
                return
            src_type, src_idx, src_card_idx = self.selected_info
            
            # Attempt Move
            success = False
            
            # Check Destination validity
            if area_type == 'foundation':
                # Only single card moves allowed to foundation
                if src_type != 'foundation':
                    # Get the card object
                    card_obj = self.get_card_object(src_type, src_idx, src_card_idx)
                    if card_obj and len(self.get_moving_cards_list(src_type, src_idx, src_card_idx)) == 1:
                        if self.game.can_move_to_foundation(card_obj):
                            # Check if foundation suit matches (implicit in can_move logic, but we need target index)
                            # Actually can_move checks *any* foundation. We need to know which one? 
                            # No, standard Klondike foundations are fixed by suit usually, or flexible.
                            # My logic: find valid foundation index.
                            f_idx = self.find_valid_foundation(card_obj)
                            if f_idx is not None:
                                self.game.move_cards(src_type, src_idx, src_card_idx, 'foundation', f_idx)
                                success = True

            elif area_type == 'tableau':
                # Check if we can move the sequence to this tableau pile
                moving_cards = self.get_moving_cards_list(src_type, src_idx, src_card_idx)
                if moving_cards:
                    if self.game.can_move_to_tableau(moving_cards, self.game.tableau[area_type and idx or 0]): # careful with idx variable name collision
                         # Note: 'idx' in clicked_item is the target tableau index
                        pass 
                    
                    # Correct logic block:
                    target_idx = idx
                    if self.game.can_move_to_tableau(moving_cards, self.game.tableau[target_idx]):
                        self.game.move_cards(src_type, src_idx, src_card_idx, 'tableau', target_idx)
                        success = True
            
            # If move successful
            if success:
                self.move_count += 1
                self.update_moves_label()
                self.selected_info = None
                
                # Check Win
                if self.game.check_win():
                    self.win_animation()
            
            if not success:
                self.selected_info = None
            self.render()

    def on_double_click(self, event):
        # Auto-move to foundation logic
        x, y = event.x, event.y
        clicked_item = self.get_clicked_area(x, y)
        
        if not clicked_item: return
        
        area_type, idx, card_idx = clicked_item
        
        # Only allow auto-move from Waste or Tableau top card
        if area_type == 'waste':
            card_obj = self.game.waste[-1]
            f_idx = self.find_valid_foundation(card_obj)
            if f_idx is not None:
                self.game.move_cards('waste', -1, -1, 'foundation', f_idx)
                self.move_count += 1
                self.update_moves_label()
                self.render()
                if self.game.check_win():
                    self.win_animation()
        elif area_type == 'tableau':
            pile = self.game.tableau[idx]
            if pile and pile[-1].face_up: # Must be top card
                card_obj = pile[-1]
                f_idx = self.find_valid_foundation(card_obj)
                if f_idx is not None:
                    self.game.move_cards('tableau', idx, len(pile)-1, 'foundation', f_idx)
                    self.move_count += 1
                    self.update_moves_label()
                    self.render()
                    if self.game.check_win():
                        self.win_animation()

    def win_animation(self):
        # Classic bouncing cards: launch foundation cards one by one
        import random
        self._win_cards = []
        for i in range(4):
            fx, fy = self.get_card_pos(f'foundation_{i}')
            for card in reversed(self.game.foundations[i]):
                self._win_cards.append([card, fx, fy, random.choice([-6,-4,4,6]), -random.randint(8,14)])
        self._win_step()

    def _win_step(self):
        if not getattr(self, '_win_cards', None):
            return
        card, x, y, vx, vy = self._win_cards[0]
        self.draw_card(self.canvas, card, x, y)
        vy += 1  # gravity
        x += vx; y += vy
        h = self.canvas.winfo_height()
        if y + self.CARD_H >= h:
            y = h - self.CARD_H
            vy = -abs(vy) * 0.75
            if abs(vy) < 3:
                self._win_cards.pop(0)
                self.after(30, self._win_step)
                return
        self._win_cards[0] = [card, x, y, vx, vy]
        if x < -self.CARD_W or x > self.canvas.winfo_width():
            self._win_cards.pop(0)
        self.after(16, self._win_step)

    def find_valid_foundation(self, card):
        for i in range(4):
            pile = self.game.foundations[i]
            if not pile:
                if card.value == 1: return i
            else:
                top = pile[-1]
                if card.suit == top.suit and card.value == top.value + 1:
                    return i
        return None

    def get_moving_cards_list(self, type, idx, card_idx):
        if type == 'tableau':
            return self.game.tableau[idx][card_idx:]
        elif type == 'waste':
            return [self.game.waste[-1]]
        elif type == 'foundation':
            return [self.game.foundations[idx][-1]]
        return []

    def get_card_object(self, type, idx, card_idx):
        if type == 'tableau':
            pile = self.game.tableau[idx]
            if 0 <= card_idx < len(pile): return pile[card_idx]
        elif type == 'waste':
            if self.game.waste: return self.game.waste[-1]
        elif type == 'foundation':
            if self.game.foundations[idx]: return self.game.foundations[idx][-1]
        return None

    def get_clicked_area(self, x, y):
        # Returns (type, pile_index, card_index_in_pile) or None
        
        # Check Stock
        sx, sy = self.get_card_pos('stock')
        if sx <= x <= sx+self.CARD_W and sy <= y <= sy+self.CARD_H:
            return ('stock', -1, -1)
            
        # Check Waste
        wx, wy = self.get_card_pos('waste')
        if wx <= x <= wx+self.CARD_W and wy <= y <= wy+self.CARD_H:
            return ('waste', -1, -1)
            
        # Check Foundations
        for i in range(4):
            fx, fy = self.get_card_pos(f'foundation_{i}')
            if fx <= x <= fx+self.CARD_W and fy <= y <= fy+self.CARD_H:
                return ('foundation', i, -1)
                
        # Check Tableau (Reverse order to catch top cards first visually?)
        # Actually, simpler logic: iterate piles. Inside pile, iterate cards reverse to find hit.
        for i in range(7):
            tx, ty = self.get_card_pos(f'tableau_{i}')
            pile = self.game.tableau[i]
            
            # If pile empty, check the placeholder box
            if not pile:
                if tx <= x <= tx+self.CARD_W and ty <= y <= ty+self.CARD_H:
                    return ('tableau', i, -1) # -1 indicates empty pile target
            
            # Check cards from top to bottom (visual stack order)
            # The last card is drawn at the bottom of the visual stack? No, list end is bottom visually.
            # List[0] is top visually. List[-1] is bottom visually.
            # Wait, standard solitaire: Card 0 is top, Card 1 is below it.
            # My render loop: curr_y increases. So List[0] is top-most visually.
            
            # However, user clicks usually target the visible part of a card.
            # Only the LAST card in the list is fully clickable? 
            # No, stacked cards show their top edge.
            
            # Let's calculate Y ranges.
            curr_y = ty
            hit_card_idx = -1
            
            for idx, card in enumerate(pile):
                # Check if click is within this card's visible area
                # If it's the last card, full height. If not, just STACK_OFFSET_DOWN?
                # Simplified: check bounding box. 
                # Since we draw top-down, later cards cover earlier cards except the top strip.
                
                # But wait, `create_rectangle` draws in order. Later items are on top.
                # So if I click a card, it's likely the one drawn last that covers that point?
                # Actually, simply checking geometry is enough.
                
                # A card occupies y to y+H. 
                # But visually, only y to y+OFFSET is visible for all but the last card.
                
                if tx <= x <= tx+self.CARD_W:
                    # Check Y overlap
                    if curr_y <= y < curr_y + self.CARD_H:
                        # This is a candidate. 
                        # But if there are cards below it, they might cover this spot?
                        # No, cards below are at curr_y + offset.
                        pass
                        
                # We need to determine which card index corresponds to the click.
                # If I click near the top of the stack, it's card 0.
                # If I click way down, it's the last card.
                
                # Logic: 
                if tx <= x <= tx+self.CARD_W and y >= ty:
                    # Calculate relative Y
                    dy = y - ty
                    # How many steps down?
                    # If dy < CARD_H...
                    
                    # Simplest approximation for this layout:
                    # Iterate piles. For each pile, check if click is inside the "column" area.
                    # Then determine index based on Y.
                    pass
            
            # Tableau hit test: last card full height, others top strip
            if tx <= x <= tx+self.CARD_W and pile:
                curr_y = ty
                for idx, card in enumerate(pile):
                    if idx == len(pile) - 1:
                        if curr_y <= y <= curr_y + self.CARD_H:
                            return ('tableau', i, idx)
                    else:
                        if curr_y <= y < curr_y + self.STACK_OFFSET_DOWN:
                            return ('tableau', i, idx)
                    curr_y += self.STACK_OFFSET_DOWN
        return None

def self_test():
    game = KlondikeGame()
    
    # (1) Initial layout check
    tableau_count = sum(len(pile) for pile in game.tableau)
    assert tableau_count == 28, f"Tableau count mismatch: {tableau_count}"
    assert len(game.stock) == 24, f"Stock count mismatch: {len(game.stock)}"
    
    # Setup for move tests
    # Clear piles to control state
    game.tableau = [[] for _ in range(7)]
    game.foundations = [[] for _ in range(4)]
    game.waste = []
    game.stock = []
    
    # (2) Move rules: Red 7, Black 6 on top? Or Black 6 on Red 7?
    # "Red 7 no ue ni Black 6 wa okeru" -> On top of Red 7, can place Black 6.
    red_7 = Card('♥', '7')
    black_6 = Card('♠', '6')
    red_6 = Card('♦', '6')
    
    red_7.face_up = True
    game.tableau[0].append(red_7)
    
    assert game.can_move_to_tableau([black_6], game.tableau[0]) == True, "Black 6 should move on Red 7"
    assert game.can_move_to_tableau([red_6], game.tableau[0]) == False, "Red 6 should NOT move on Red 7"
    
    # (3) Foundation rules: A ok, 2 dame (initially)
    ace_s = Card('♠', 'A')
    two_s = Card('♠', '2')
    
    # Empty foundation
    assert game.can_move_to_foundation(ace_s) == True, "Ace should move to empty foundation"
    assert game.can_move_to_foundation(two_s) == False, "2 should NOT move to empty foundation"
    
    # (4) Empty column rules: K ok, Q dame
    empty_pile = []
    king_k = Card('♣', 'K')
    queen_q = Card('♥', 'Q')
    
    assert game.can_move_to_tableau([king_k], empty_pile) == True, "King should move to empty pile"
    assert game.can_move_to_tableau([queen_q], empty_pile) == False, "Queen should NOT move to empty pile"

    print("All self-tests passed.")

if __name__ == "__main__":
    app = KlondikeGUI()
    app.mainloop()
