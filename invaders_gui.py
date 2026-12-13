import tkinter as tk
import random

# ===================== ロジック部分 =====================

class Rect:
    def __init__(self, x, y, w, h):
        self.x = x
        self.y = y
        self.w = w
        self.h = h

def rects_collide(r1, r2):
    return (r1.x < r2.x + r2.w and r1.x + r1.w > r2.x and
            r1.y < r2.y + r2.h and r1.y + r1.h > r2.y)

ENEMY_COLS = 11
ENEMY_ROWS = 5
ENEMY_W = 30
ENEMY_H = 24
ENEMY_GAP_X = 50
ENEMY_GAP_Y = 36

class Enemy:
    def __init__(self, col, row, base_x, base_y):
        self.col = col
        self.row = row
        self.alive = True
        self.rect = Rect(base_x + col * ENEMY_GAP_X, base_y + row * ENEMY_GAP_Y, ENEMY_W, ENEMY_H)

    def move(self, dx, dy):
        self.rect.x += dx
        self.rect.y += dy

class Bullet:
    def __init__(self, x, y, speed):
        self.rect = Rect(x, y, 4, 10)
        self.speed = speed

class Player:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.w = 40
        self.h = 20
        self.speed = 6

    @property
    def rect(self):
        return Rect(self.x, self.y, self.w, self.h)

class GameLogic:
    def __init__(self, width=800, height=600):
        self.width = width
        self.height = height
        self.score = 0
        self.lives = 3
        self.wave = 1
        self.game_over = False
        self.player = Player(width // 2 - 20, height - 50)
        self.player_bullet = None
        self.enemy_bullets = []
        self.enemies = []
        self.fleet_dx = 2.0
        self.base_fleet_dx = 2.0
        self.fleet_direction = 1
        self.setup_wave()

    def setup_wave(self):
        base_x = 50
        base_y = 40 + (self.wave - 1) * 15
        self.enemies = []
        for row in range(ENEMY_ROWS):
            for col in range(ENEMY_COLS):
                self.enemies.append(Enemy(col, row, base_x, base_y))
        speed_bonus = (self.wave - 1) * 0.5
        self.base_fleet_dx = 2.0 + speed_bonus
        self.fleet_dx = self.base_fleet_dx
        self.fleet_direction = 1

    @property
    def alive_enemies(self):
        return [e for e in self.enemies if e.alive]

    def move_player_left(self):
        if not self.game_over:
            self.player.x = max(0, self.player.x - self.player.speed)

    def move_player_right(self):
        if not self.game_over:
            self.player.x = min(self.width - self.player.w, self.player.x + self.player.speed)

    def fire_bullet(self):
        if not self.game_over and self.player_bullet is None:
            self.player_bullet = Bullet(self.player.x + self.player.w // 2 - 2, self.player.y - 10, -8)

    def update(self):
        if self.game_over:
            return
        self._update_fleet()
        self._update_player_bullet()
        self._update_enemy_bullets()
        self._enemy_shoot()
        self._check_game_over()
        self._check_wave_clear()

    def _update_fleet(self):
        alive = self.alive_enemies
        if not alive:
            return
        total_alive = len(alive)
        speed_mult = 1.0 + (ENEMY_ROWS * ENEMY_COLS - total_alive) * 0.05
        dx = self.fleet_dx * self.fleet_direction * speed_mult

        min_x = min(e.rect.x for e in alive)
        max_x = max(e.rect.x + e.rect.w for e in alive)

        if (dx > 0 and max_x + dx >= self.width - 10) or (dx < 0 and min_x + dx <= 10):
            for e in alive:
                e.move(0, ENEMY_GAP_Y)
            self.fleet_direction *= -1
        else:
            for e in alive:
                e.move(dx, 0)

    def _update_player_bullet(self):
        if self.player_bullet is None:
            return
        self.player_bullet.rect.y += self.player_bullet.speed
        if self.player_bullet.rect.y + self.player_bullet.rect.h < 0:
            self.player_bullet = None
            return
        for e in self.alive_enemies:
            if rects_collide(self.player_bullet.rect, e.rect):
                e.alive = False
                self.score += (ENEMY_ROWS - e.row) * 10
                self.player_bullet = None
                break

    def _update_enemy_bullets(self):
        new_bullets = []
        for b in self.enemy_bullets:
            b.rect.y += b.speed
            if b.rect.y > self.height:
                continue
            if rects_collide(b.rect, self.player.rect):
                self.lives -= 1
                self.player.x = self.width // 2 - 20
                self.player.y = self.height - 50
                if self.lives <= 0:
                    self.game_over = True
                continue
            new_bullets.append(b)
        self.enemy_bullets = new_bullets

    def _enemy_shoot(self):
        alive = self.alive_enemies
        if not alive:
            return
        if random.random() < 0.02 + self.wave * 0.005:
            shooter = random.choice(alive)
            self.enemy_bullets.append(Bullet(shooter.rect.x + shooter.rect.w // 2 - 2, shooter.rect.y + shooter.rect.h, 4))

    def _check_game_over(self):
        for e in self.alive_enemies:
            if e.rect.y + e.rect.h >= self.player.y:
                self.game_over = True
                return

    def _check_wave_clear(self):
        if not self.alive_enemies:
            self.wave += 1
            self.setup_wave()

    def restart(self):
        self.__init__(self.width, self.height)

# ===================== GUI部分 =====================

ENEMY_PATTERNS = [
    # Row pattern templates - each is a list of (dx, dy, w, h) relative rects for dot-pixel style
    [(2,0,4,4),(10,0,4,4),(18,0,4,4),
     (0,4,6,4),(8,4,6,4),(16,4,6,4),(24,4,4,4),
     (0,8,26,4),
     (2,12,4,4),(8,12,4,4),(14,12,4,4),(20,12,4,4),
     (4,16,4,4),(18,16,4,4)],
    [(4,0,4,4),(18,0,4,4),
     (2,4,22,4),
     (0,8,4,4),(8,8,10,4),(22,8,4,4),
     (0,12,26,4),
     (0,16,4,4),(22,16,4,4)],
    [(6,0,4,4),(16,0,4,4),
     (4,4,4,4),(18,4,4,4),
     (2,8,22,4),
     (2,12,4,4),(20,12,4,4),
     (6,16,4,4),(16,16,4,4)],
    [(2,2,22,4),
     (0,6,4,4),(8,6,10,4),(22,6,4,4),
     (0,10,26,4),
     (4,14,4,4),(18,14,4,4)],
    [(8,0,10,4),
     (4,4,4,4),(18,4,4,4),
     (2,8,22,4),
     (4,12,4,4),(18,12,4,4),
     (8,16,10,4)],
]

class GameGUI:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("インベーダー")
        self.root.resizable(False, False)
        self.canvas = tk.Canvas(self.root, width=800, height=600, bg="black")
        self.canvas.pack()
        self.logic = GameLogic(800, 600)
        self.restart_btn = None

        self.root.bind("<Left>", lambda e: self.logic.move_player_left())
        self.root.bind("<Right>", lambda e: self.logic.move_player_right())
        self.root.bind("<space>", lambda e: self.logic.fire_bullet())

        self._draw()
        self._game_loop()

    def _draw(self):
        self.canvas.delete("all")
        if self.logic.game_over:
            self._draw_game_over()
            return

        self._draw_player()
        self._draw_enemies()
        self._draw_bullets()
        self._draw_hud()

    def _draw_player(self):
        p = self.logic.player
        # 本体
        self.canvas.create_rectangle(p.x, p.y + 8, p.x + p.w, p.y + p.h, fill="cyan", outline="white")
        # 砲身
        cx = p.x + p.w // 2
        self.canvas.create_rectangle(cx - 3, p.y, cx + 3, p.y + 10, fill="white", outline="cyan")
        # コックピット
        self.canvas.create_polygon(cx - 6, p.y + 8, cx, p.y + 2, cx + 6, p.y + 8, fill="blue", outline="cyan")

    def _draw_enemies(self):
        for e in self.logic.alive_enemies:
            pattern = ENEMY_PATTERNS[e.row % len(ENEMY_PATTERNS)]
            colors = ["#ff4444", "#ff8800", "#ffff00", "#44ff44", "#4488ff"]
            color = colors[e.row % len(colors)]
            for (dx, dy, w, h) in pattern:
                rx = e.rect.x + dx
                ry = e.rect.y + dy
                self.canvas.create_rectangle(rx, ry, rx + w, ry + h, fill=color, outline="")

    def _draw_bullets(self):
        if self.logic.player_bullet:
            b = self.logic.player_bullet
            self.canvas.create_rectangle(b.rect.x, b.rect.y, b.rect.x + b.rect.w, b.rect.y + b.rect.h, fill="white", outline="cyan")
        for b in self.logic.enemy_bullets:
            self.canvas.create_oval(b.rect.x - 1, b.rect.y - 1, b.rect.x + b.rect.w + 1, b.rect.y + b.rect.h + 1, fill="red", outline="orange")

    def _draw_hud(self):
        self.canvas.create_text(10, 15, anchor="w", text=f"SCORE: {self.logic.score}", fill="white", font=("Courier", 14))
        self.canvas.create_text(300, 15, anchor="w", text=f"WAVE: {self.logic.wave}", fill="yellow", font=("Courier", 14))
        lives_text = "LIVES: " + " ♥ ".join(["■"] * self.logic.lives)
        self.canvas.create_text(500, 15, anchor="w", text=lives_text, fill="cyan", font=("Courier", 14))

    def _draw_game_over(self):
        self.canvas.create_rectangle(200, 200, 600, 380, fill="#111", outline="red", width=3)
        self.canvas.create_text(400, 250, text="GAME OVER", fill="red", font=("Courier", 36, "bold"))
        self.canvas.create_text(400, 300, text=f"FINAL SCORE: {self.logic.score}", fill="white", font=("Courier", 18))
        self.canvas.create_text(400, 340, text=f"WAVE: {self.logic.wave}", fill="yellow", font=("Courier", 16))

        if self.restart_btn is None:
            self.restart_btn = tk.Button(self.root, text="RESTART", command=self._restart,
                                         font=("Courier", 14), bg="#333", fg="white")
            self.restart_btn.place(x=350, y=350, width=100, height=35)

    def _restart(self):
        if self.restart_btn:
            self.restart_btn.destroy()
            self.restart_btn = None
        self.logic.restart()

    def _game_loop(self):
        self.logic.update()
        self._draw()
        self.root.after(16, self._game_loop)

    def run(self):
        self.root.mainloop()

# ===================== セルフテスト =====================

def self_test():
    # (1) 矩形同士の当たり判定
    r1 = Rect(0, 0, 10, 10)
    r2 = Rect(5, 5, 10, 10)
    assert rects_collide(r1, r2), "Test1a: 重なる矩形は衝突すべき"

    r3 = Rect(20, 20, 10, 10)
    assert not rects_collide(r1, r3), "Test1b: 重ならない矩形は衝突しないはず"

    r4 = Rect(10, 0, 10, 10)
    assert not rects_collide(r1, r4), "Test1c: 辺が接するだけなら衝突しないはず"

    # (2) 編隊が右端に着いたら反転して一段下がる
    logic = GameLogic(800, 600)
    alive = logic.alive_enemies
    max_right = max(e.rect.x + e.rect.w for e in alive)
    # 右端まで移動させる
    steps = (logic.width - max_right) // int(abs(logic.fleet_dx)) + 2
    initial_y = min(e.rect.y for e in logic.alive_enemies)
    initial_dir = logic.fleet_direction
    for _ in range(steps):
        logic._update_fleet()
    assert logic.fleet_direction != initial_dir, "Test2a: 反転していない"
    new_min_y = min(e.rect.y for e in logic.alive_enemies)
    assert new_min_y > initial_y, "Test2b: 一段下がっていない"

    # (3) 敵を1体消すと残り数が減る
    logic2 = GameLogic(800, 600)
    count_before = len(logic2.alive_enemies)
    logic2.enemies[0].alive = False
    count_after = len(logic2.alive_enemies)
    assert count_after == count_before - 1, "Test3: 敵を消すと残り数が減るはず"

    print("All self_tests passed!")

# ===================== エントリポイント =====================

if __name__ == "__main__":
    GameGUI().run()
