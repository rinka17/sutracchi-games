import tkinter as tk

EMPTY = 0
BLACK = 1
WHITE = 2

DIRECTIONS = [(-1,-1),(-1,0),(-1,1),(0,-1),(0,1),(1,-1),(1,0),(1,1)]


def create_board():
    board = [[EMPTY]*8 for _ in range(8)]
    board[3][3] = WHITE
    board[3][4] = BLACK
    board[4][3] = BLACK
    board[4][4] = WHITE
    return board


def count_flips(board, row, col, player):
    if board[row][col] != EMPTY:
        return []
    opponent = WHITE if player == BLACK else BLACK
    all_flips = []
    for dr, dc in DIRECTIONS:
        flips = []
        r, c = row + dr, col + dc
        while 0 <= r < 8 and 0 <= c < 8 and board[r][c] == opponent:
            flips.append((r, c))
            r += dr
            c += dc
        if flips and 0 <= r < 8 and 0 <= c < 8 and board[r][c] == player:
            all_flips.extend(flips)
    return all_flips


def get_legal_moves(board, player):
    moves = []
    for r in range(8):
        for c in range(8):
            if count_flips(board, r, c, player):
                moves.append((r, c))
    return moves


def apply_move(board, row, col, player):
    flips = count_flips(board, row, col, player)
    if not flips:
        return False
    board[row][col] = player
    for r, c in flips:
        board[r][c] = player
    return True


def cpu_choose_move(board):
    moves = get_legal_moves(board, WHITE)
    if not moves:
        return None
    corners = [(r, c) for r, c in moves if (r, c) in [(0, 0), (0, 7), (7, 0), (7, 7)]]
    if corners:
        import random
        return random.choice(corners)
    import random
    return random.choice(moves)


def count_stones(board):
    black = sum(row.count(BLACK) for row in board)
    white = sum(row.count(WHITE) for row in board)
    return black, white


class OthelloGUI:
    CELL = 60
    MARGIN_LEFT = 35
    MARGIN_TOP = 35

    def __init__(self):
        self.root = tk.Tk()
        self.root.title("オセロ")
        self.root.resizable(False, False)
        self.board = create_board()
        self.current_player = BLACK
        self.game_over = False

        total_w = self.MARGIN_LEFT + 8 * self.CELL + 10
        total_h = self.MARGIN_TOP + 8 * self.CELL + 50
        self.canvas = tk.Canvas(self.root, width=total_w, height=total_h, bg="dark slate gray", highlightthickness=0)
        self.canvas.pack(padx=5, pady=(5, 0))

        info_frame = tk.Frame(self.root)
        info_frame.pack(pady=5)
        self.status_label = tk.Label(info_frame, text="", font=("Helvetica", 12))
        self.status_label.pack(side=tk.LEFT, padx=10)
        self.restart_btn = tk.Button(info_frame, text="リスタート", command=self.restart, font=("Helvetica", 11))
        self.restart_btn.pack(side=tk.LEFT, padx=10)

        self.draw_board()
        self.update_status()

    def cell_to_xy(self, row, col):
        x = self.MARGIN_LEFT + col * self.CELL
        y = self.MARGIN_TOP + row * self.CELL
        return x, y

    def xy_to_cell(self, px, py):
        col = (px - self.MARGIN_LEFT) // self.CELL
        row = (py - self.MARGIN_TOP) // self.CELL
        if 0 <= row < 8 and 0 <= col < 8:
            return int(row), int(col)
        return None

    def draw_board(self):
        self.canvas.delete("all")
        for r in range(8):
            for c in range(8):
                x, y = self.cell_to_xy(r, c)
                color = "#2d7a2d" if (r + c) % 2 == 0 else "#1f6b1f"
                self.canvas.create_rectangle(x, y, x + self.CELL, y + self.CELL, fill=color, outline="#1a5c1a")

        for i in range(9):
            x = self.MARGIN_LEFT + i * self.CELL
            y = self.MARGIN_TOP + i * self.CELL
            self.canvas.create_line(x, self.MARGIN_TOP, x, self.MARGIN_TOP + 8 * self.CELL, fill="#1a5c1a")
            self.canvas.create_line(self.MARGIN_LEFT, y, self.MARGIN_LEFT + 8 * self.CELL, y, fill="#1a5c1a")

        labels = "abcdefgh"
        for i in range(8):
            x = self.MARGIN_LEFT + i * self.CELL + self.CELL // 2
            self.canvas.create_text(x, self.MARGIN_TOP - 15, text=labels[i], fill="white", font=("Helvetica", 11, "bold"))
        for i in range(8):
            y = self.MARGIN_TOP + i * self.CELL + self.CELL // 2
            self.canvas.create_text(self.MARGIN_LEFT - 15, y, text=str(i + 1), fill="white", font=("Helvetica", 11, "bold"))

        for r in range(8):
            for c in range(8):
                if self.board[r][c] != EMPTY:
                    self.draw_stone(r, c, self.board[r][c])

        if not self.game_over and self.current_player == BLACK:
            legal = get_legal_moves(self.board, BLACK)
            for r, c in legal:
                x, y = self.cell_to_xy(r, c)
                cx = x + self.CELL // 2
                cy = y + self.CELL // 2
                self.canvas.create_oval(cx - 5, cy - 5, cx + 5, cy + 5, fill="yellow", outline="")

        black_count, white_count = count_stones(self.board)
        score_text = f"● {black_count}  ○ {white_count}"
        self.canvas.create_text(self.MARGIN_LEFT + 4 * self.CELL, self.MARGIN_TOP + 8 * self.CELL + 20, text=score_text, fill="white", font=("Helvetica", 13, "bold"))

    def draw_stone(self, row, col, color):
        x, y = self.cell_to_xy(row, col)
        pad = 6
        cx = x + self.CELL // 2
        cy = y + self.CELL // 2
        r = self.CELL // 2 - pad
        if color == BLACK:
            self.canvas.create_oval(cx - r, cy - r, cx + r, cy + r, fill="black", outline="#333")
        else:
            self.canvas.create_oval(cx - r, cy - r, cx + r, cy + r, fill="white", outline="#ccc")

    def update_status(self):
        black_count, white_count = count_stones(self.board)
        if self.game_over:
            if black_count > white_count:
                msg = f"ゲーム終了  ● {black_count} - ○ {white_count}  黒(人間)の勝ち！"
            elif white_count > black_count:
                msg = f"ゲーム終了  ● {black_count} - ○ {white_count}  白(CPU)の勝ち！"
            else:
                msg = f"ゲーム終了  ● {black_count} - ○ {white_count}  引き分け！"
            self.status_label.config(text=msg)
        elif self.current_player == BLACK:
            self.status_label.config(text=f"● {black_count}  ○ {white_count}   人間(黒)の手番です")
        else:
            self.status_label.config(text=f"● {black_count}  ○ {white_count}   CPU(白)の思考中...")

    def on_click(self, event):
        if self.game_over or self.current_player != BLACK:
            return
        cell = self.xy_to_cell(event.x, event.y)
        if cell is None:
            return
        row, col = cell
        if not apply_move(self.board, row, col, BLACK):
            return
        self.draw_board()
        self.update_status()
        self.root.after(100, self.check_next_turn)

    def check_next_turn(self):
        if self.game_over:
            return
        next_player = WHITE if self.current_player == BLACK else BLACK
        next_moves = get_legal_moves(self.board, next_player)
        current_moves = get_legal_moves(self.board, self.current_player)

        if not next_moves and not current_moves:
            self.game_over = True
            self.draw_board()
            self.update_status()
            return

        if not next_moves:
            self.current_player = self.current_player
        else:
            self.current_player = next_player

        self.draw_board()
        self.update_status()

        if self.current_player == WHITE and not self.game_over:
            self.root.after(500, self.cpu_move)

    def cpu_move(self):
        move = cpu_choose_move(self.board)
        if move is None:
            self.current_player = BLACK
            self.draw_board()
            self.update_status()
            return
        apply_move(self.board, move[0], move[1], WHITE)
        self.check_next_turn()

    def restart(self):
        self.board = create_board()
        self.current_player = BLACK
        self.game_over = False
        self.draw_board()
        self.update_status()

    def run(self):
        self.canvas.bind("<Button-1>", self.on_click)
        self.root.mainloop()


def self_test():
    board = create_board()
    legal = get_legal_moves(board, BLACK)
    assert len(legal) == 4, f"初期合法手は4つのはず: {len(legal)} found"
    assert (2, 3) in legal or (3, 2) in legal or (4, 5) in legal or (5, 4) in legal

    board[2][3] = EMPTY
    flips = count_flips(board, 2, 3, BLACK)
    assert len(flips) == 1, f"d3反転は1枚のはず: {len(flips)}"
    print("self_test passed.")


if __name__ == "__main__":
    app = OthelloGUI()
    app.run()
