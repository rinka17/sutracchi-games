import random
import tkinter as tk

# ==================== ロジック部分 (GUI非依存) ====================

BOARD_WIDTH = 10
BOARD_HEIGHT = 20

PIECES = {
    'I': [[(0, 0), (0, 1), (0, 2), (0, 3)],
          [(0, 0), (1, 0), (2, 0), (3, 0)]],
    'O': [[(0, 0), (0, 1), (1, 0), (1, 1)],
          [(0, 0), (0, 1), (1, 0), (1, 1)]],
    'T': [[(0, 1), (1, 0), (1, 1), (1, 2)],
          [(0, 1), (1, 1), (1, 2), (2, 1)],
          [(1, 0), (1, 1), (1, 2), (2, 1)],
          [(0, 1), (1, 0), (1, 1), (2, 1)]],
    'S': [[(0, 1), (0, 2), (1, 0), (1, 1)],
          [(0, 0), (1, 0), (1, 1), (2, 1)]],
    'Z': [[(0, 0), (0, 1), (1, 1), (1, 2)],
          [(0, 1), (1, 0), (1, 1), (2, 0)]],
    'J': [[(0, 0), (1, 0), (1, 1), (1, 2)],
          [(0, 0), (0, 1), (0, 2), (1, 0)],
          [(0, 0), (0, 1), (0, 2), (1, 2)],
          [(0, 2), (1, 0), (1, 1), (1, 2)]],
    'L': [[(0, 2), (1, 0), (1, 1), (1, 2)],
          [(0, 0), (0, 1), (0, 2), (1, 2)],
          [(0, 0), (0, 1), (0, 2), (1, 0)],
          [(0, 0), (1, 0), (1, 1), (1, 2)]],
}

PIECE_COLORS = {
    'I': '#00FFFF',
    'O': '#FFFF00',
    'T': '#AA00FF',
    'S': '#00FF00',
    'Z': '#FF0000',
    'J': '#0000FF',
    'L': '#FFA500',
}

PIECE_TYPES = ['I', 'O', 'T', 'S', 'Z', 'J', 'L']


class Piece:
    def __init__(self, piece_type):
        self.type = piece_type
        self.rotation = 0
        self.row = 0
        self.col = 3

    def get_cells(self):
        return [(self.row + dr, self.col + dc) for dr, dc in PIECES[self.type][self.rotation]]

    def rotated(self, direction=1):
        new_rot = (self.rotation + direction) % len(PIECES[self.type])
        p = Piece(self.type)
        p.rotation = new_rot
        p.row = self.row
        p.col = self.col
        return p


class TetrisLogic:
    def __init__(self):
        self.board = [[None] * BOARD_WIDTH for _ in range(BOARD_HEIGHT)]
        self.score = 0
        self.lines_cleared = 0
        self.level = 1
        self.current_piece = None
        self.next_piece_type = None
        self.game_over = False
        self._bag = []

    def reset(self):
        self.board = [[None] * BOARD_WIDTH for _ in range(BOARD_HEIGHT)]
        self.score = 0
        self.lines_cleared = 0
        self.level = 1
        self.current_piece = None
        self.next_piece_type = None
        self.game_over = False
        self._bag = []
        self.spawn_piece()

    def _next_from_bag(self):
        if not self._bag:
            self._bag = list(PIECE_TYPES)
            random.shuffle(self._bag)
        return self._bag.pop()

    def spawn_piece(self):
        if self.next_piece_type is None:
            self.next_piece_type = self._next_from_bag()
        piece_type = self.next_piece_type
        self.next_piece_type = self._next_from_bag()
        self.current_piece = Piece(piece_type)
        self.current_piece.row = 0
        self.current_piece.col = 3
        if self.is_collision(self.current_piece):
            self.game_over = True

    def is_collision(self, piece):
        for r, c in piece.get_cells():
            if c < 0 or c >= BOARD_WIDTH:
                return True
            if r >= BOARD_HEIGHT:
                return True
            if r >= 0 and self.board[r][c] is not None:
                return True
        return False

    def move(self, d_row, d_col):
        if self.game_over or self.current_piece is None:
            return False
        piece = Piece(self.current_piece.type)
        piece.rotation = self.current_piece.rotation
        piece.row = self.current_piece.row + d_row
        piece.col = self.current_piece.col + d_col
        if not self.is_collision(piece):
            self.current_piece = piece
            return True
        return False

    def rotate(self):
        if self.game_over or self.current_piece is None:
            return False
        rotated = self.current_piece.rotated(1)
        # wall kick offsets
        for dr, dc in [(0, 0), (0, -1), (0, 1), (-1, 0), (-2, 0)]:
            test = Piece(rotated.type)
            test.rotation = rotated.rotation
            test.row = rotated.row + dr
            test.col = rotated.col + dc
            if not self.is_collision(test):
                self.current_piece = test
                return True
        return False

    def hard_drop(self):
        if self.game_over or self.current_piece is None:
            return 0
        count = 0
        while self.move(1, 0):
            count += 1
        self.score += count * 2
        self.lock_piece()
        return count

    def lock_piece(self):
        if self.current_piece is None:
            return
        for r, c in self.current_piece.get_cells():
            if 0 <= r < BOARD_HEIGHT and 0 <= c < BOARD_WIDTH:
                self.board[r][c] = self.current_piece.type
        self.clear_lines()
        self.spawn_piece()

    def clear_lines(self):
        new_board = [row for row in self.board if any(cell is None for cell in row)]
        cleared = BOARD_HEIGHT - len(new_board)
        if cleared > 0:
            for _ in range(cleared):
                new_board.insert(0, [None] * BOARD_WIDTH)
            self.board = new_board
            self.lines_cleared += cleared
            score_table = {1: 100, 2: 300, 3: 500, 4: 800}
            self.score += score_table.get(cleared, 0) * self.level
            new_level = self.lines_cleared // 10 + 1
            self.level = new_level

    def get_drop_interval(self):
        # milliseconds per drop based on level
        base = 500
        interval = max(50, base - (self.level - 1) * 45)
        return interval


# ==================== GUI部分 ====================

CELL_SIZE = 28
SIDE_PANEL_WIDTH = 160


class TetrisGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("テトリス")
        self.logic = TetrisLogic()
        self.running = False

        main_frame = tk.Frame(root)
        main_frame.pack(padx=10, pady=10)

        self.canvas = tk.Canvas(
            main_frame,
            width=BOARD_WIDTH * CELL_SIZE,
            height=BOARD_HEIGHT * CELL_SIZE,
            bg='#1a1a2e',
            relief='sunken',
            bd=2
        )
        self.canvas.grid(row=0, column=0, rowspan=3)

        side_frame = tk.Frame(main_frame, width=SIDE_PANEL_WIDTH)
        side_frame.grid(row=0, column=1, padx=(15, 0), sticky='n')

        tk.Label(side_frame, text="スコア", font=('Arial', 14, 'bold')).pack(anchor='w')
        self.score_label = tk.Label(side_frame, text="0", font=('Arial', 18))
        self.score_label.pack(anchor='w', pady=(0, 15))

        tk.Label(side_frame, text="レベル", font=('Arial', 14, 'bold')).pack(anchor='w')
        self.level_label = tk.Label(side_frame, text="1", font=('Arial', 18))
        self.level_label.pack(anchor='w', pady=(0, 15))

        tk.Label(side_frame, text="ライン", font=('Arial', 14, 'bold')).pack(anchor='w')
        self.lines_label = tk.Label(side_frame, text="0", font=('Arial', 18))
        self.lines_label.pack(anchor='w', pady=(0, 20))

        tk.Label(side_frame, text="NEXT", font=('Arial', 14, 'bold')).pack(anchor='w')
        self.next_canvas = tk.Canvas(
            side_frame, width=4 * CELL_SIZE + 4, height=4 * CELL_SIZE + 4,
            bg='#1a1a2e', relief='sunken', bd=2
        )
        self.next_canvas.pack(anchor='w', pady=(5, 20))

        self.start_button = tk.Button(side_frame, text="スタート", font=('Arial', 12), command=self.start_game)
        self.start_button.pack(fill='x', pady=3)

        self.restart_button = tk.Button(side_frame, text="リスタート", font=('Arial', 12), command=self.restart_game)
        self.restart_button.pack(fill='x', pady=3)

        tk.Label(side_frame, text="操作:", font=('Arial', 10)).pack(anchor='w', pady=(15, 0))
        controls = "←→:移動\n↓:ソフトドロップ\n↑:回転\nSpace:ハードドロップ"
        tk.Label(side_frame, text=controls, font=('Arial', 9), justify='left').pack(anchor='w')

        self.game_over_label = tk.Label(
            main_frame, text="GAME OVER", font=('Arial', 24, 'bold'), fg='red'
        )

        self.root.bind('<Key>', self.on_key)
        self.logic.reset()
        self.running = False
        self.draw_board()
        self.draw_next()
        self.update_labels()

    def start_game(self):
        if not self.running:
            self.running = True
            self.schedule_drop()

    def restart_game(self):
        self.running = False
        self.logic.reset()
        self.game_over_label.place_forget()
        self.draw_board()
        self.draw_next()
        self.update_labels()
        self.start_button.config(text="スタート")

    def on_key(self, event):
        if not self.running or self.logic.game_over:
            return
        key = event.keysym
        if key == 'Left':
            self.logic.move(0, -1)
        elif key == 'Right':
            self.logic.move(0, 1)
        elif key == 'Down':
            self.logic.move(1, 0)
            self.logic.score += 1
        elif key == 'Up':
            self.logic.rotate()
        elif key == 'space':
            self.logic.hard_drop()
        else:
            return
        self.draw_board()
        self.update_labels()

    def schedule_drop(self):
        if not self.running or self.logic.game_over:
            if self.logic.game_over:
                self.show_game_over()
            return
        interval = self.logic.get_drop_interval()
        self.root.after(interval, self.auto_drop)

    def auto_drop(self):
        if not self.running or self.logic.game_over:
            if self.logic.game_over:
                self.show_game_over()
            return
        if not self.logic.move(1, 0):
            self.logic.lock_piece()
            if self.logic.game_over:
                self.show_game_over()
                return
        self.draw_board()
        self.update_labels()
        self.schedule_drop()

    def show_game_over(self):
        self.running = False
        self.game_over_label.place(in_=self.canvas, relx=0.5, rely=0.5, anchor='center')
        self.start_button.config(text="スタート")

    def draw_board(self):
        self.canvas.delete('all')
        # grid lines
        for r in range(BOARD_HEIGHT + 1):
            y = r * CELL_SIZE
            self.canvas.create_line(0, y, BOARD_WIDTH * CELL_SIZE, y, fill='#333355', width=1)
        for c in range(BOARD_WIDTH + 1):
            x = c * CELL_SIZE
            self.canvas.create_line(x, 0, x, BOARD_HEIGHT * CELL_SIZE, fill='#333355', width=1)

        # locked pieces
        for r in range(BOARD_HEIGHT):
            for c in range(BOARD_WIDTH):
                if self.logic.board[r][c] is not None:
                    color = PIECE_COLORS[self.logic.board[r][c]]
                    x1 = c * CELL_SIZE + 1
                    y1 = r * CELL_SIZE + 1
                    x2 = (c + 1) * CELL_SIZE - 1
                    y2 = (r + 1) * CELL_SIZE - 1
                    self.canvas.create_rectangle(x1, y1, x2, y2, fill=color, outline='')

        # current piece
        if self.logic.current_piece and not self.logic.game_over:
            color = PIECE_COLORS[self.logic.current_piece.type]
            for r, c in self.logic.current_piece.get_cells():
                if 0 <= r < BOARD_HEIGHT:
                    x1 = c * CELL_SIZE + 1
                    y1 = r * CELL_SIZE + 1
                    x2 = (c + 1) * CELL_SIZE - 1
                    y2 = (r + 1) * CELL_SIZE - 1
                    self.canvas.create_rectangle(x1, y1, x2, y2, fill=color, outline='')

    def draw_next(self):
        self.next_canvas.delete('all')
        if self.logic.next_piece_type is None:
            return
        piece_type = self.logic.next_piece_type
        color = PIECE_COLORS[piece_type]
        cells = PIECES[piece_type][0]
        # center in the next canvas
        max_r = max(r for r, c in cells)
        max_c = max(c for r, c in cells)
        offset_r = (4 - max_r - 1) / 2.0
        offset_c = (4 - max_c - 1) / 2.0
        for dr, dc in cells:
            r = int(dr + offset_r)
            c = int(dc + offset_c)
            x1 = c * CELL_SIZE + 2
            y1 = r * CELL_SIZE + 2
            x2 = (c + 1) * CELL_SIZE + 1
            y2 = (r + 1) * CELL_SIZE + 1
            self.next_canvas.create_rectangle(x1, y1, x2, y2, fill=color, outline='')

    def update_labels(self):
        self.score_label.config(text=str(self.logic.score))
        self.level_label.config(text=str(self.logic.level))
        self.lines_label.config(text=str(self.logic.lines_cleared))


# ==================== セルフテスト ====================

def self_test():
    logic = TetrisLogic()
    logic.reset()

    # (1) 空盤面でIミノが衝突しない
    test_piece = Piece('I')
    test_piece.row = 0
    test_piece.col = 3
    assert not logic.is_collision(test_piece), "空盤面でIミノが衝突してしまった"

    # (2) 底に置いたら衝突する
    bottom_piece = Piece('O')
    bottom_piece.row = BOARD_HEIGHT - 2
    bottom_piece.col = 4
    assert not logic.is_collision(bottom_piece), "底の直前にOミノが衝突してはならない"
    below_piece = Piece('O')
    below_piece.row = BOARD_HEIGHT
    below_piece.col = 4
    assert logic.is_collision(below_piece), "盤面外にOミノが衝突判定されていない"

    # (3) 1行揃えたらライン消去で1行消える
    logic2 = TetrisLogic()
    logic2.board = [[None] * BOARD_WIDTH for _ in range(BOARD_HEIGHT)]
    # 最下行を埋める
    for c in range(BOARD_WIDTH):
        logic2.board[BOARD_HEIGHT - 1][c] = 'I'
    initial_height = sum(1 for row in logic2.board if any(cell is not None for cell in row))
    assert initial_height == 1, "初期状態で埋まった行が1つでない"
    logic2.clear_lines()
    # ライン消去後、その行は消えているはず
    filled_rows = sum(1 for row in logic2.board if any(cell is not None for cell in row))
    assert filled_rows == 0, "ライン消去後も埋まった行が残っている"
    # ボードの高さが変わらないこと（空行が補充される）
    assert len(logic2.board) == BOARD_HEIGHT, "ボードの高さが変わってしまった"

    print("self_test: ALL PASSED")


# ==================== エントリーポイント ====================

if __name__ == "__main__":
    root = tk.Tk()
    app = TetrisGUI(root)
    root.resizable(False, False)
    root.mainloop()
