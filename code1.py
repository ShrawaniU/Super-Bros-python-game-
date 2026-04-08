import pygame
import sys
import random
import math

# Initialize pygame
pygame.init()
pygame.mixer.init()
jump_snd=pygame.mixer.Sound("jump.wav.mp3")
jump_snd.play()
coin_snd=pygame.mixer.Sound("coin.wav.mp3")
coin_snd.play()
stomp_snd=pygame.mixer.Sound("stomp.wav.mp3")
stomp_snd.play()
win_snd=pygame.mixer.Sound("win.wav.mp3")
win_snd.play()
dead_snd=pygame.mixer.Sound("dead.wav.mp3")
dead_snd.play()




# Constants
SCREEN_WIDTH = 900
SCREEN_HEIGHT = 550
FPS = 60
GRAVITY = 0.6
JUMP_FORCE = -14
PLAYER_SPEED = 4
SCROLL_THRESH = 300

# Colors
WHITE      = (255, 255, 255)
BLACK      = (0,   0,   0)
RED        = (220, 50,  50)
BLUE       = (70,  130, 200)
GREEN      = (60,  160, 60)
DARK_GREEN = (34,  100, 34)
BROWN      = (139, 90,  43)
YELLOW     = (255, 210, 0)
ORANGE     = (230, 100, 20)
SKY_BLUE   = (107, 196, 255)
CLOUD_WHITE= (240, 248, 255)
COIN_GOLD  = (255, 200, 0)
PIPE_GREEN = (0,   180, 0)
DARK_PIPE  = (0,   130, 0)
BRICK_RED  = (180, 80,  40)
BRICK_DARK = (140, 55,  20)
MUSHROOM_R = (220, 60,  60)
GOOMBA_BR  = (150, 90,  30)
STAR_YELLOW= (255, 240, 50)

screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption("🍄 Super Bros")
clock = pygame.time.Clock()

# Fonts
try:
    font_big   = pygame.font.SysFont("Arial", 48, bold=True)
    font_med   = pygame.font.SysFont("Arial", 28, bold=True)
    font_small = pygame.font.SysFont("Arial", 20, bold=True)
    font_hud   = pygame.font.SysFont("Courier New", 22, bold=True)
except:
    font_big   = pygame.font.Font(None, 54)
    font_med   = pygame.font.Font(None, 34)
    font_small = pygame.font.Font(None, 26)
    font_hud   = pygame.font.Font(None, 28)

# ── Sound generation ────────────────────────────────────────────────────────
def make_beep(freq, duration_ms, vol=0.3, wave="square"):
    sample_rate = 22050
    n = int(sample_rate * duration_ms / 1000)
    buf = bytearray(n * 2)
    for i in range(n):
        t = i / sample_rate
        if wave == "square":
            v = vol if math.sin(2 * math.pi * freq * t) > 0 else -vol
        else:
            v = vol * math.sin(2 * math.pi * freq * t)
        s = int(v * 32767)
        buf[2*i]   = s & 0xFF
        buf[2*i+1] = (s >> 8) & 0xFF
    snd = pygame.sndarray.make_sound(
        __import__("array").array("h", [int.from_bytes(buf[2*i:2*i+2], "little", signed=True) for i in range(n)])
    )
    return snd

try:
    jump_snd  = make_beep(520, 90)
    coin_snd  = make_beep(900, 60)
    dead_snd  = make_beep(200, 300)
    stomp_snd = make_beep(300, 80)
    win_snd   = make_beep(700, 200)
    SOUND_OK  = True
except:
    SOUND_OK  = False

def play(snd):
    if SOUND_OK:
        try: snd.play()
        except: pass

# ── Drawing helpers ──────────────────────────────────────────────────────────
def draw_brick(surf, x, y, w=48, h=24, scroll=0):
    rx = x - scroll
    if rx + w < 0 or rx > SCREEN_WIDTH: return
    pygame.draw.rect(surf, BRICK_RED,  (rx, y, w, h))
    pygame.draw.rect(surf, BRICK_DARK, (rx, y, w, h), 2)
    pygame.draw.line(surf, BRICK_DARK, (rx, y+h//2), (rx+w, y+h//2), 1)
    pygame.draw.line(surf, BRICK_DARK, (rx+w//2, y), (rx+w//2, y+h//2), 1)

def draw_pipe(surf, x, top_y, h, scroll=0):
    rx = x - scroll
    W, cap = 52, 10
    if rx + W < 0 or rx > SCREEN_WIDTH: return
    # body
    pygame.draw.rect(surf, PIPE_GREEN, (rx+4, top_y+cap, W-8, h))
    pygame.draw.rect(surf, DARK_PIPE,  (rx+4, top_y+cap, W-8, h), 2)
    # cap
    pygame.draw.rect(surf, PIPE_GREEN, (rx, top_y, W, cap+6))
    pygame.draw.rect(surf, DARK_PIPE,  (rx, top_y, W, cap+6), 2)

def draw_question_block(surf, x, y, scroll=0, hit=False):
    rx = x - scroll
    S = 32
    if rx + S < 0 or rx > SCREEN_WIDTH: return
    col = (180, 140, 20) if hit else YELLOW
    pygame.draw.rect(surf, col, (rx, y, S, S))
    pygame.draw.rect(surf, BROWN, (rx, y, S, S), 3)
    if not hit:
        txt = font_small.render("?", True, BROWN)
        surf.blit(txt, (rx + S//2 - txt.get_width()//2, y + S//2 - txt.get_height()//2))

def draw_coin_sprite(surf, cx, cy, r=10):
    pygame.draw.circle(surf, COIN_GOLD, (cx, cy), r)
    pygame.draw.circle(surf, YELLOW, (cx-2, cy-2), r-4)

def draw_goomba(surf, x, y, scroll=0, frame=0):
    rx = int(x - scroll)
    W, H = 32, 28
    if rx + W < 0 or rx > SCREEN_WIDTH: return
    # body
    pygame.draw.ellipse(surf, GOOMBA_BR, (rx, y+6, W, H-6))
    # head
    pygame.draw.ellipse(surf, GOOMBA_BR, (rx+2, y, W-4, 20))
    # eyes
    eye_y = y + 6
    pygame.draw.circle(surf, WHITE, (rx+8, eye_y), 5)
    pygame.draw.circle(surf, WHITE, (rx+W-8, eye_y), 5)
    pygame.draw.circle(surf, BLACK, (rx+9 + frame, eye_y+1), 3)
    pygame.draw.circle(surf, BLACK, (rx+W-7 + frame, eye_y+1), 3)
    # feet
    foot_x = rx + (4 if frame==0 else 8)
    pygame.draw.ellipse(surf, BROWN, (foot_x, y+H-6, 12, 8))
    pygame.draw.ellipse(surf, BROWN, (rx+W-foot_x+rx-4, y+H-6, 12, 8))

def draw_mario(surf, x, y, scroll=0, facing=1, jumping=False, frame=0):
    rx = int(x - scroll)
    if rx + 32 < 0 or rx > SCREEN_WIDTH: return
    # Hat
    hat_color = RED
    pygame.draw.rect(surf, hat_color, (rx+4, y, 24, 10))
    pygame.draw.rect(surf, hat_color, (rx+2, y+6, 28, 8))
    # Face
    pygame.draw.rect(surf, (255, 200, 140), (rx+4, y+10, 24, 14))
    # Eyes
    eye_x = rx + (18 if facing == 1 else 10)
    pygame.draw.circle(surf, BLACK, (eye_x, y+15), 2)
    # Mustache
    pygame.draw.rect(surf, BROWN, (rx+8, y+20, 16, 3))
    # Body (overalls)
    pygame.draw.rect(surf, BLUE, (rx+4, y+24, 24, 14))
    pygame.draw.rect(surf, RED,  (rx+6, y+24, 20, 6))
    # Buttons
    pygame.draw.circle(surf, YELLOW, (rx+11, y+27), 2)
    pygame.draw.circle(surf, YELLOW, (rx+21, y+27), 2)
    # Legs
    leg_off = frame * 3 if not jumping else 0
    pygame.draw.rect(surf, BLUE,  (rx+4,  y+38, 10, 10))
    pygame.draw.rect(surf, BLUE,  (rx+18, y+38, 10, 10))
    pygame.draw.rect(surf, BROWN, (rx+2,  y+44+leg_off, 12, 6))
    pygame.draw.rect(surf, BROWN, (rx+18, y+44-leg_off, 12, 6))

def draw_flag(surf, x, scroll=0):
    rx = x - scroll
    if rx + 20 < 0 or rx > SCREEN_WIDTH: return
    pygame.draw.rect(surf, (180, 160, 100), (rx+9, 80, 4, SCREEN_HEIGHT-110))
    pygame.draw.polygon(surf, GREEN, [(rx+13, 80), (rx+13, 110), (rx+40, 95)])

def draw_cloud(surf, x, y, scroll=0):
    rx = x - scroll * 0.3  # parallax
    if rx + 100 < 0 or rx > SCREEN_WIDTH: return
    for ox, oy, r in [(0,20,20),(20,10,25),(45,5,30),(70,10,25),(90,20,20)]:
        pygame.draw.circle(surf, CLOUD_WHITE, (int(rx+ox), int(y+oy)), r)

def draw_mountain(surf, x, y, scroll=0):
    rx = x - scroll * 0.5
    pygame.draw.polygon(surf, (140, 160, 140), [
        (rx, y), (rx+80, y-120), (rx+160, y)
    ])
    pygame.draw.polygon(surf, WHITE, [
        (rx+65, y-100), (rx+80, y-120), (rx+95, y-100)
    ])

# ── Game Objects ─────────────────────────────────────────────────────────────
class Platform:
    def __init__(self, x, y, w, h, kind="ground"):
        self.rect = pygame.Rect(x, y, w, h)
        self.kind = kind  # "ground","brick","question","pipe_top"
        self.hit  = False

class Coin:
    def __init__(self, x, y):
        self.x, self.y = x, y
        self.collected = False
        self.anim = 0

class Enemy:
    def __init__(self, x, y):
        self.x, self.y = float(x), float(y)
        self.vy = 0
        self.vx = -1.5
        self.dead = False
        self.squished = False
        self.squish_timer = 0
        self.w, self.h = 32, 28
        self.frame = 0
        self.frame_timer = 0

    def update(self, platforms, scroll):
        if self.squished:
            self.squish_timer -= 1
            if self.squish_timer <= 0:
                self.dead = True
            return
        self.vy += GRAVITY
        self.y  += self.vy
        self.x  += self.vx
        # Ground collision
        er = pygame.Rect(int(self.x), int(self.y), self.w, self.h)
        for p in platforms:
            if er.colliderect(p.rect):
                if self.vy > 0 and er.bottom - self.vy <= p.rect.top + 8:
                    self.y  = p.rect.top - self.h
                    self.vy = 0
                elif self.vy < 0:
                    self.vy = 0
                elif self.vx != 0:
                    self.vx *= -1
        # Turn at screen edges
        if self.x < scroll - 100 or self.x > scroll + SCREEN_WIDTH + 100:
            self.vx *= -1
        # Animate
        self.frame_timer += 1
        if self.frame_timer > 15:
            self.frame_timer = 0
            self.frame = 1 - self.frame

    def draw(self, surf, scroll):
        if self.dead: return
        if self.squished:
            rx = int(self.x - scroll)
            pygame.draw.ellipse(surf, GOOMBA_BR, (rx, int(self.y)+18, self.w, 10))
        else:
            draw_goomba(surf, self.x, int(self.y), scroll, self.frame)

class FloatingText:
    def __init__(self, x, y, text, color=YELLOW):
        self.x, self.y = x, y
        self.text  = text
        self.color = color
        self.timer = 60
        self.vy    = -2

    def update(self):
        self.timer -= 1
        self.y     += self.vy
        self.vy    *= 0.95

    def draw(self, surf, scroll):
        if self.timer <= 0: return
        alpha = min(255, self.timer * 4)
        txt   = font_small.render(self.text, True, self.color)
        surf.blit(txt, (int(self.x - scroll - txt.get_width()//2), int(self.y)))

class Player:
    def __init__(self, x, y):
        self.x, self.y  = float(x), float(y)
        self.vx, self.vy = 0.0, 0.0
        self.on_ground   = False
        self.facing      = 1
        self.jumping     = False
        self.frame       = 0
        self.frame_timer = 0
        self.w, self.h   = 28, 48
        self.dead        = False
        self.dead_timer  = 0
        self.invincible  = 0

    def rect(self):
        return pygame.Rect(int(self.x), int(self.y), self.w, self.h)

    def update(self, platforms, keys, scroll):
        if self.dead:
            self.dead_timer += 1
            self.vy += GRAVITY
            self.y  += self.vy
            return

        if self.invincible > 0: self.invincible -= 1

        # Input
        
        
        self.vx = 0
        if keys[pygame.K_LEFT]  or keys[pygame.K_a]:
            self.vx    = -PLAYER_SPEED
            self.facing = -1
        if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            self.vx    = PLAYER_SPEED
            self.facing = 1
        if (keys[pygame.K_SPACE] or keys[pygame.K_UP] or keys[pygame.K_w]) and self.on_ground:
            self.vy       = JUMP_FORCE
            self.on_ground = False
            self.jumping   = True
            play(jump_snd)

        self.vy += GRAVITY
        self.vy  = min(self.vy, 18)
        self.x  += self.vx
        self.y  += self.vy

        # Collisions
        pr = self.rect()
        self.on_ground = False
        for p in platforms:
            if pr.colliderect(p.rect):
                if self.vy > 0 and pr.bottom - self.vy*1.2 <= p.rect.top + 10:
                    self.y      = p.rect.top - self.h
                    self.vy     = 0
                    self.on_ground = True
                    self.jumping   = False
                elif self.vy < 0 and pr.top + self.vy >= p.rect.bottom - 10:
                    self.vy = 2
                    self.y  = p.rect.bottom
                    if p.kind == "question" and not p.hit:
                        p.hit = True
                        play(coin_snd)
                elif self.vx > 0:
                    self.x = p.rect.left - self.w
                elif self.vx < 0:
                    self.x = p.rect.right

        # Animate walk
        if self.vx != 0 and self.on_ground:
            self.frame_timer += 1
            if self.frame_timer > 8:
                self.frame_timer = 0
                self.frame = 1 - self.frame
        else:
            self.frame = 0

    def draw(self, surf, scroll):
        if self.dead: return
        if self.invincible > 0 and self.invincible % 6 < 3: return
        draw_mario(surf, self.x, int(self.y), scroll, self.facing, self.jumping, self.frame)

# ── Level builder ─────────────────────────────────────────────────────────────
def build_level():
    platforms = []
    coins     = []
    enemies   = []
    GROUND_Y  = SCREEN_HEIGHT - 60

    def ground(x, w):
        platforms.append(Platform(x, GROUND_Y, w, 60, "ground"))

    def brick(x, y):
        platforms.append(Platform(x, y, 48, 24, "brick"))

    def question(x, y):
        platforms.append(Platform(x, y, 32, 32, "question"))

    def pipe(x, h=80):
        top_y = GROUND_Y - h
        platforms.append(Platform(x, top_y, 52, h+60, "pipe"))

    def coin(x, y):
        coins.append(Coin(x, y))

    def enemy(x, y):
        enemies.append(Enemy(x, y))

    # Ground sections
    ground(0,    600)
    ground(650,  300)
    ground(1000, 400)
    ground(1450, 200)
    ground(1700, 800)
    ground(2550, 300)
    ground(2900, 1200)

    # Brick platforms
    for i in range(3): brick(200 + i*52, GROUND_Y - 120)
    for i in range(4): brick(500 + i*52, GROUND_Y - 160)
    for i in range(3): brick(1050 + i*52, GROUND_Y - 130)
    for i in range(5): brick(1800 + i*52, GROUND_Y - 150)
    for i in range(3): brick(2200 + i*52, GROUND_Y - 120)
    for i in range(4): brick(2600 + i*52, GROUND_Y - 160)

    # Question blocks
    question(230, GROUND_Y - 200)
    question(380, GROUND_Y - 200)
    question(730, GROUND_Y - 180)
    question(1100, GROUND_Y - 220)
    question(1820, GROUND_Y - 230)
    question(2230, GROUND_Y - 200)
    question(2650, GROUND_Y - 240)

    # Pipes
    pipe(350,  70)
    pipe(750,  90)
    pipe(1350, 100)
    pipe(2100, 80)
    pipe(2500, 110)

    # Coins
    for i in range(6): coin(130 + i*40, GROUND_Y - 80)
    for i in range(4): coin(550 + i*40, GROUND_Y - 200)
    for i in range(5): coin(1060 + i*40, GROUND_Y - 80)
    for i in range(6): coin(1800 + i*40, GROUND_Y - 200)
    for i in range(4): coin(2600 + i*40, GROUND_Y - 200)

    # Enemies
    for ex in [450, 800, 1050, 1400, 1900, 2150, 2600, 2850]:
        enemies.append(Enemy(ex, GROUND_Y - 28))

    flag_x = 3900
    return platforms, coins, enemies, flag_x, GROUND_Y

# ── Particle system ───────────────────────────────────────────────────────────
class Particle:
    def __init__(self, x, y, vx, vy, color, life):
        self.x, self.y = x, y
        self.vx, self.vy = vx, vy
        self.color = color
        self.life  = life
        self.max_l = life

    def update(self):
        self.x  += self.vx
        self.y  += self.vy
        self.vy += 0.3
        self.life -= 1

    def draw(self, surf, scroll):
        if self.life <= 0: return
        alpha = int(255 * self.life / self.max_l)
        r = max(2, int(5 * self.life / self.max_l))
        pygame.draw.circle(surf, self.color, (int(self.x - scroll), int(self.y)), r)

# ── Main game ─────────────────────────────────────────────────────────────────
def game_loop():
    platforms, coins, enemies, flag_x, GROUND_Y = build_level()
    player = Player(80, GROUND_Y - 48)
    scroll       = 0
    score        = 0
    lives        = 3
    game_over    = False
    won          = False
    particles    = []
    float_texts  = []
    clouds       = [(random.randint(0, 4000), random.randint(30, 180)) for _ in range(20)]
    mountains    = [(random.randint(0, 4000), GROUND_Y - random.randint(80, 180)) for _ in range(15)]
    frame        = 0

    def respawn():
        nonlocal scroll, player
        player = Player(80, GROUND_Y - 48)
        scroll = 0

    def spawn_particles(x, y, color, n=12):
        for _ in range(n):
            a  = random.uniform(0, 2*math.pi)
            sp = random.uniform(2, 6)
            particles.append(Particle(x, y, math.cos(a)*sp, math.sin(a)*sp - 3, color, random.randint(20, 40)))

    running = True
    while running:
        clock.tick(FPS)
        frame += 1
        keys  = pygame.key.get_pressed()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit(); sys.exit()
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    return "menu"
                if (game_over or won) and event.key == pygame.K_r:
                    return "game"

        if not game_over and not won:
            player.update(platforms, keys, scroll)

            # Scroll
            if player.x - scroll > SCREEN_WIDTH - SCROLL_THRESH:
                scroll = player.x - (SCREEN_WIDTH - SCROLL_THRESH)
            if player.x - scroll < SCROLL_THRESH and scroll > 0:
                scroll = max(0, player.x - SCROLL_THRESH)

            # Death by falling
            if player.y > SCREEN_HEIGHT + 100 and not player.dead:
                player.dead = True
                player.vy   = -10
                play(dead_snd)

            if player.dead and player.dead_timer > 90:
                lives -= 1
                if lives <= 0:
                    game_over = True
                else:
                    respawn()

            # Coin collection
            pr = player.rect()
            for c in coins:
                if not c.collected:
                    cr = pygame.Rect(int(c.x)-10, int(c.y)-10, 20, 20)
                    if pr.colliderect(cr):
                        c.collected = True
                        score += 100
                        play(coin_snd)
                        spawn_particles(c.x, c.y, COIN_GOLD, 8)
                        float_texts.append(FloatingText(c.x, c.y, "+100"))

            # Enemy update & collision
            for e in enemies:
                e.update(platforms, scroll)
                if not e.dead and player.invincible == 0:
                    er = pygame.Rect(int(e.x), int(e.y), e.w, e.h)
                    if pr.colliderect(er):
                        # Stomp?
                        if player.vy > 1 and pr.bottom < er.centery + 8:
                            e.squished     = True
                            e.squish_timer = 30
                            player.vy      = -8
                            score         += 200
                            play(stomp_snd)
                            spawn_particles(e.x + 16, e.y, GOOMBA_BR)
                            float_texts.append(FloatingText(e.x+16, e.y, "+200", ORANGE))
                        elif not player.dead:
                            player.dead    = True
                            player.vy      = -10
                            play(dead_snd)

            # Question block coin reward
            for p in platforms:
                if p.kind == "question" and p.hit:
                    pass  # visual handled

            # Flag / win
            flag_r = pygame.Rect(flag_x, 80, 20, SCREEN_HEIGHT)
            if pr.colliderect(flag_r):
                won   = True
                score += 1000
                play(win_snd)

        # ── Drawing ──────────────────────────────────────────────────────────
        # Sky gradient
        for row in range(SCREEN_HEIGHT):
            t = row / SCREEN_HEIGHT
            r = int(107 + (180-107)*t)
            g = int(196 + (220-196)*t)
            b = int(255 + (255-255)*t)
            pygame.draw.line(screen, (r, g, b), (0, row), (SCREEN_WIDTH, row))

        # Mountains
        for mx, my in mountains:
            draw_mountain(screen, mx, my, scroll)

        # Clouds
        for cx, cy in clouds:
            draw_cloud(screen, cx, cy, scroll)

        # Platforms
        for p in platforms:
            rx = p.rect.x - scroll
            if rx + p.rect.w < 0 or rx > SCREEN_WIDTH: continue
            if p.kind == "ground":
                pygame.draw.rect(screen, GREEN, (rx, p.rect.y, p.rect.w, 14))
                pygame.draw.rect(screen, DARK_GREEN, (rx, p.rect.y+14, p.rect.w, p.rect.h-14))
            elif p.kind == "brick":
                draw_brick(screen, p.rect.x, p.rect.y, p.rect.w, p.rect.h, scroll)
            elif p.kind == "question":
                draw_question_block(screen, p.rect.x, p.rect.y, scroll, p.hit)
            elif p.kind == "pipe":
                draw_pipe(screen, p.rect.x, p.rect.y, p.rect.h, scroll)

        # Flag
        draw_flag(screen, flag_x, scroll)

        # Coins
        for c in coins:
            if not c.collected:
                c.anim = (c.anim + 1) % 60
                bob    = int(math.sin(c.anim * 0.15) * 3)
                draw_coin_sprite(screen, int(c.x - scroll), int(c.y) + bob)

        # Enemies
        for e in enemies:
            e.draw(screen, scroll)

        # Player
        player.draw(screen, scroll)

        # Particles
        for pt in particles[:]:
            pt.update()
            pt.draw(screen, scroll)
            if pt.life <= 0: particles.remove(pt)

        # Floating texts
        for ft in float_texts[:]:
            ft.update()
            ft.draw(screen, scroll)
            if ft.timer <= 0: float_texts.remove(ft)

        # HUD
        hud_bg = pygame.Surface((SCREEN_WIDTH, 44), pygame.SRCALPHA)
        hud_bg.fill((0, 0, 0, 120))
        screen.blit(hud_bg, (0, 0))
        screen.blit(font_hud.render(f"SCORE: {score:06d}", True, WHITE), (14, 10))
        screen.blit(font_hud.render(f"LIVES: {'♥ '*lives}", True, RED), (SCREEN_WIDTH//2 - 80, 10))
        screen.blit(font_hud.render("ESC: Menu | R: Restart", True, (200,200,200)), (SCREEN_WIDTH-260, 10))

        if game_over:
            ov = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
            ov.fill((0, 0, 0, 160))
            screen.blit(ov, (0, 0))
            screen.blit(font_big.render("GAME OVER", True, RED),   (SCREEN_WIDTH//2-130, SCREEN_HEIGHT//2-60))
            screen.blit(font_med.render(f"Score: {score}", True, WHITE), (SCREEN_WIDTH//2-70, SCREEN_HEIGHT//2+10))
            screen.blit(font_small.render("Press R to retry | ESC for menu", True, YELLOW), (SCREEN_WIDTH//2-155, SCREEN_HEIGHT//2+60))

        if won:
            ov = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
            ov.fill((0, 0, 0, 140))
            screen.blit(ov, (0, 0))
            # animated stars
            for i in range(8):
                a = frame * 0.05 + i * math.pi / 4
                sx = SCREEN_WIDTH//2 + int(math.cos(a) * 120)
                sy = SCREEN_HEIGHT//2 - 80 + int(math.sin(a) * 40)
                draw_coin_sprite(screen, sx, sy, 14)
            screen.blit(font_big.render("YOU WIN! 🎉", True, STAR_YELLOW), (SCREEN_WIDTH//2-160, SCREEN_HEIGHT//2-70))
            screen.blit(font_med.render(f"Final Score: {score}", True, WHITE), (SCREEN_WIDTH//2-100, SCREEN_HEIGHT//2+10))
            screen.blit(font_small.render("Press R to play again | ESC for menu", True, YELLOW), (SCREEN_WIDTH//2-175, SCREEN_HEIGHT//2+60))

        pygame.display.flip()

# ── Menu ──────────────────────────────────────────────────────────────────────
def menu_screen():
    t = 0
    while True:
        clock.tick(FPS)
        t += 1
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit(); sys.exit()
            if event.type == pygame.KEYDOWN:
                if event.key in (pygame.K_RETURN, pygame.K_SPACE):
                    return
                if event.key == pygame.K_ESCAPE:
                    pygame.quit(); sys.exit()

        # Background
        for row in range(SCREEN_HEIGHT):
            tr = row / SCREEN_HEIGHT
            pygame.draw.line(screen, (
                int(30 + 80*tr), int(60 + 100*tr), int(150 + 80*tr)
            ), (0, row), (SCREEN_WIDTH, row))

        # Animated coins
        for i in range(10):
            a  = t * 0.03 + i * math.pi / 5
            cx = int(SCREEN_WIDTH/2 + math.cos(a) * 200)
            cy = int(SCREEN_HEIGHT/2 + math.sin(a*1.7) * 120)
            draw_coin_sprite(screen, cx, cy, 12)

        # Title shadow
        title = font_big.render("SUPER  BROS", True, BLACK)
        screen.blit(title, (SCREEN_WIDTH//2 - title.get_width()//2 + 3, 103))
        title = font_big.render("SUPER  BROS", True, YELLOW)
        screen.blit(title, (SCREEN_WIDTH//2 - title.get_width()//2, 100))

        # Mario preview (centered)
        draw_mario(screen, SCREEN_WIDTH//2 - 14, SCREEN_HEIGHT//2 - 24, 0,
                   1, False, (t // 10) % 2)

        # Controls
        blink = font_med.render("▶  PRESS ENTER TO PLAY  ◀", True,
                                WHITE if (t//20)%2==0 else YELLOW)
        screen.blit(blink, (SCREEN_WIDTH//2 - blink.get_width()//2, SCREEN_HEIGHT - 170))

        controls = [
            "Arrow Keys / WASD — Move & Jump",
            "SPACE — Jump",
            "ESC — Menu | R — Restart",
        ]
        for i, line in enumerate(controls):
            s = font_small.render(line, True, (200, 230, 255))
            screen.blit(s, (SCREEN_WIDTH//2 - s.get_width()//2, SCREEN_HEIGHT - 110 + i*26))

        pygame.display.flip()

# ── Entry point ───────────────────────────────────────────────────────────────
def main():
    while True:
        menu_screen()
        result = game_loop()
        if result == "menu":
            continue

if __name__ == "__main__":
    main()
