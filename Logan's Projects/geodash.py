"""
GEO DASH  -  a tiny one-level rhythm runner in the spirit of Geometry Dash.

Controls
    SPACE / UP / W / Left-click   jump  (hold to keep jumping)
    ESC                           back to menu / quit

Touch yellow PADS to launch high, and press jump while inside a yellow ORB
to jump again in mid-air. Spikes and the sides of blocks are deadly.

Requires: pygame  (pip install pygame-ce)
"""
import array
import bisect
import colorsys
import math
import random
import sys

import pygame

# ----------------------------------------------------------------------------
# Tunables
# ----------------------------------------------------------------------------
W, H = 960, 540
FPS = 60
TILE = 48
GROUND_Y = 432
ROWS = 6
PLAYER_SCREEN_X = 280

SPEED = 6.6          # px / frame
GRAVITY = 0.92
JUMP_V = -15.5
PAD_V = -22
ORB_V = -14.4
MAX_FALL = 24
SPIN = 5.6           # degrees / frame while airborne
BPM = 128

P1 = (110, 255, 120)   # player main colour
P2 = (0, 220, 255)     # player secondary colour
YELLOW = (255, 220, 60)
JUMP_KEYS = (pygame.K_SPACE, pygame.K_UP, pygame.K_w)

# ----------------------------------------------------------------------------
# The level.  Each chunk is a list of rows (top -> bottom); the LAST row sits
# on the ground.  Chunks are glued left-to-right.
#   #  block      ^  spike      _  jump pad      o  jump orb
# ----------------------------------------------------------------------------
LEVEL_CHUNKS = [
    [" " * 20],
    ["      ^         "],
    ["      ^         "],
    ["     ^^         "],
    ["           ##       ",
     "      ##   ##       "],
    ["     ^^^          "],
    ["       ^   ^   ^      "],
    ["               ^      ",
     "    ###    ######     "],
    ["         ####      ",
     "         ####      ",
     "     _   ####      "],
    ["        o              ",
     "                       ",
     "      ^^^^^^           "],
    ["   ^    ^^    ^       "],
    ["           ##          ",
     "      ##               ",
     " ##                    ",
     "^^^^^^^^^^^^^^^^       "],
    ["   _^^^^^       "],
    ["        o   o            ",
     "                         ",
     "      ^^^^^^^^^          "],
    ["    #     ##     ###       "],
    ["  ^   ^^   ^^^        "],
    [" " * 26],
]

DEMO_CHUNKS = [[" " * 14]] + [
    ["      ^       "], ["     ^^        "], ["          ^       "], ["    ###        "],
] * 80


# ----------------------------------------------------------------------------
# Helpers
# ----------------------------------------------------------------------------
def hsv(h, s, v):
    r, g, b = colorsys.hsv_to_rgb(h % 1.0, s, v)
    return int(r * 255), int(g * 255), int(b * 255)


def lerp(a, b, t):
    return a + (b - a) * t


def lerp_col(c1, c2, t):
    return tuple(int(lerp(c1[i], c2[i], t)) for i in range(3))


def scale_col(c, k):
    return tuple(max(0, min(255, int(v * k))) for v in c[:3])


def ease_out_back(t):
    t = max(0.0, min(1.0, t))
    c1, c3 = 1.70158, 2.70158
    return 1 + c3 * (t - 1) ** 3 + c1 * (t - 1) ** 2


_glow_cache = {}


def glow_surf(radius, color):
    radius = max(2, int(radius) // 2 * 2)
    color = tuple(min(255, int(c) // 16 * 16) for c in color[:3])
    key = (radius, color)
    s = _glow_cache.get(key)
    if s is None:
        if len(_glow_cache) > 800:
            _glow_cache.clear()
        s = pygame.Surface((radius * 2, radius * 2))
        s.fill((0, 0, 0))
        for i in range(radius, 0, -2):
            k = (1 - i / radius) ** 2
            pygame.draw.circle(s, scale_col(color, k), (radius, radius), i)
        _glow_cache[key] = s
    return s


def blit_glow(surf, pos, radius, color):
    g = glow_surf(radius, color)
    r = g.get_width() // 2
    surf.blit(g, (int(pos[0]) - r, int(pos[1]) - r), special_flags=pygame.BLEND_ADD)


_font_cache = {}


def font(size):
    f = _font_cache.get(size)
    if f is None:
        f = pygame.font.SysFont("arialblack,arial,freesansbold", size)
        _font_cache[size] = f
    return f


def draw_text(surf, text, size, color, center, shadow=True, scale=1.0, anchor="center"):
    img = font(size).render(text, True, color)
    if scale != 1.0:
        img = pygame.transform.rotozoom(img, 0, scale)
    rect = img.get_rect(**{anchor: center})
    if shadow:
        sh = font(size).render(text, True, (0, 0, 0))
        if scale != 1.0:
            sh = pygame.transform.rotozoom(sh, 0, scale)
        sh.set_alpha(140)
        surf.blit(sh, rect.move(3, 4))
    surf.blit(img, rect)
    return rect


# ----------------------------------------------------------------------------
# Level
# ----------------------------------------------------------------------------
class Obj:
    __slots__ = ("kind", "x", "y", "rect", "hit")

    def __init__(self, kind, x, y):
        self.kind, self.x, self.y = kind, x, y
        self.rect = pygame.Rect(x, y, TILE, TILE)
        if kind == "spike":       # forgiving hitbox, like the real thing
            self.hit = pygame.Rect(x + 17, y + 20, TILE - 34, TILE - 22)
        elif kind == "pad":
            self.hit = pygame.Rect(x + 6, y + TILE - 12, TILE - 12, 12)
        elif kind == "orb":
            self.hit = self.rect.inflate(14, 14)
        else:
            self.hit = self.rect


class Level:
    KINDS = {"#": "block", "^": "spike", "_": "pad", "o": "orb"}

    def __init__(self, chunks):
        rows = [""] * ROWS
        for chunk in chunks:
            lines = [""] * (ROWS - len(chunk)) + list(chunk)
            w = max(len(l) for l in lines)
            for i in range(ROWS):
                rows[i] += lines[i].ljust(w)
        self.objs = []
        for r, row in enumerate(rows):
            for c, ch in enumerate(row):
                kind = self.KINDS.get(ch)
                if kind:
                    self.objs.append(Obj(kind, c * TILE, GROUND_Y - (ROWS - r) * TILE))
        self.objs.sort(key=lambda o: o.x)
        self.xs = [o.x for o in self.objs]
        self.length = len(rows[0]) * TILE
        self.end_x = self.length - 12 * TILE

    def near(self, x0, x1):
        i = bisect.bisect_left(self.xs, x0 - TILE)
        j = bisect.bisect_right(self.xs, x1)
        return self.objs[i:j]


# ----------------------------------------------------------------------------
# Player physics (no drawing here, so it can be simulated headless)
# ----------------------------------------------------------------------------
class Player:
    def __init__(self):
        self.x = 0.0
        self.y = float(GROUND_Y - TILE)
        self.vy = 0.0
        self.on_ground = True
        self.angle = 0.0
        self.dead = False
        self.buffer = 0
        self.used = frozenset()

    def clone(self):
        p = Player.__new__(Player)
        p.__dict__.update(self.__dict__)
        return p

    @property
    def center(self):
        return self.x + TILE / 2, self.y + TILE / 2

    def update(self, level, hold, pressed):
        events = []
        if pressed:
            self.buffer = 8
        elif self.buffer > 0:
            self.buffer -= 1

        was_ground = self.on_ground
        prev_bottom = self.y + TILE
        self.x += SPEED
        self.vy = min(self.vy + GRAVITY, MAX_FALL)
        self.y += self.vy
        self.on_ground = False

        if self.y + TILE >= GROUND_Y:
            self.y = float(GROUND_Y - TILE)
            self.vy = 0.0
            self.on_ground = True

        nearby = level.near(self.x - TILE, self.x + 2 * TILE)
        pr = pygame.Rect(round(self.x), round(self.y), TILE, TILE)

        # solid blocks first: land on top, die on sides / underside
        for o in nearby:
            if o.kind == "block" and pr.colliderect(o.rect):
                if self.vy >= 0 and prev_bottom <= o.rect.top + 12:
                    self.y = float(o.rect.top - TILE)
                    self.vy = 0.0
                    self.on_ground = True
                    pr.y = round(self.y)
                else:
                    self.dead = True
                    return ["die"]

        for o in nearby:
            k = o.kind
            if k == "spike":
                if pr.colliderect(o.hit):
                    self.dead = True
                    return ["die"]
            elif k == "pad":
                if pr.colliderect(o.hit) and o not in self.used:
                    self.vy = PAD_V
                    self.on_ground = False
                    self.used = self.used | {o}
                    events.append(("pad", o))
            elif k == "orb":
                if self.buffer > 0 and pr.colliderect(o.hit) and o not in self.used:
                    self.vy = ORB_V
                    self.on_ground = False
                    self.buffer = 0
                    self.used = self.used | {o}
                    events.append(("orb", o))

        if self.on_ground and not was_ground:
            events.append("land")

        if self.on_ground and hold:
            self.vy = JUMP_V
            self.on_ground = False
            self.buffer = 0
            events.append("jump")

        # visual spin
        if self.on_ground:
            target = round(self.angle / 90) * 90
            self.angle += (target - self.angle) * 0.45
        else:
            self.angle -= SPIN
        return events


# ----------------------------------------------------------------------------
# Particles
# ----------------------------------------------------------------------------
class Particle:
    __slots__ = ("x", "y", "vx", "vy", "life", "max_life", "size", "color",
                 "grav", "glow", "drag", "rot", "vrot")

    def __init__(self, x, y, vx, vy, life, size, color, grav=0.0, glow=False, drag=0.97):
        self.x, self.y, self.vx, self.vy = x, y, vx, vy
        self.life = self.max_life = life
        self.size, self.color, self.grav, self.glow, self.drag = size, color, grav, glow, drag
        self.rot = random.uniform(0, math.tau)
        self.vrot = random.uniform(-0.3, 0.3)


class Particles:
    def __init__(self):
        self.items = []

    def clear(self):
        self.items.clear()

    def add(self, *a, **kw):
        self.items.append(Particle(*a, **kw))

    def burst(self, x, y, n, color, speed=(2, 8), size=(3, 7), life=(25, 50),
              grav=0.25, glow=False, angle=0.0, spread=math.tau, drag=0.96):
        for _ in range(n):
            a = angle + random.uniform(-spread / 2, spread / 2)
            s = random.uniform(*speed)
            self.items.append(Particle(x, y, math.cos(a) * s, math.sin(a) * s,
                                       random.randint(*life), random.uniform(*size),
                                       color, grav, glow, drag))

    def update(self):
        alive = []
        for p in self.items:
            p.life -= 1
            if p.life <= 0:
                continue
            p.vx *= p.drag
            p.vy = p.vy * p.drag + p.grav
            p.x += p.vx
            p.y += p.vy
            p.rot += p.vrot
            if p.y > GROUND_Y - 2 and p.vy > 0 and not p.glow:   # bounce on floor
                p.y = GROUND_Y - 2
                p.vy *= -0.4
                p.vx *= 0.7
            alive.append(p)
        self.items = alive

    def draw(self, surf, fx, camx, ox, oy):
        for p in self.items:
            t = p.life / p.max_life
            sx, sy = p.x - camx + ox, p.y + oy
            if sx < -60 or sx > W + 60:
                continue
            if p.glow:
                blit_glow(fx, (sx, sy), p.size * 2.5 * (0.4 + 0.6 * t), scale_col(p.color, t))
            else:
                s = p.size * (0.3 + 0.7 * t)
                c, sn = math.cos(p.rot) * s, math.sin(p.rot) * s
                pts = [(sx + c, sy + sn), (sx - sn, sy + c), (sx - c, sy - sn), (sx + sn, sy - c)]
                pygame.draw.polygon(surf, p.color, pts)


class Ring:
    def __init__(self, x, y, color, speed=6.0, life=30, width=6, r=10):
        self.x, self.y, self.color = x, y, color
        self.r, self.speed, self.life, self.max_life, self.width = r, speed, life, life, width

    def update(self):
        self.r += self.speed
        self.speed *= 0.94
        self.life -= 1
        return self.life > 0

    def draw(self, fx, camx, ox, oy):
        t = self.life / self.max_life
        pygame.draw.circle(fx, scale_col(self.color, t), (int(self.x - camx + ox), int(self.y + oy)),
                           int(self.r), max(1, int(self.width * t)))


# ----------------------------------------------------------------------------
# Procedural audio (no asset files needed)
# ----------------------------------------------------------------------------
class Audio:
    def __init__(self):
        self.ok = False
        try:
            init = pygame.mixer.get_init()
            if not init or init[1] != -16:
                return
            self.rate, _, self.ch = init
            self.music = self._sound(self._make_music())
            self.music.set_volume(0.45)
            self.sfx = {
                "die": self._sound(self._make_death()),
                "pad": self._sound(self._make_chirp(380, 1300, 0.18)),
                "orb": self._sound(self._make_chirp(600, 1500, 0.14)),
                "win": self._sound(self._make_win()),
                "click": self._sound(self._make_chirp(500, 900, 0.07)),
            }
            for k, v in self.sfx.items():
                v.set_volume(0.5 if k != "die" else 0.7)
            self.ok = True
        except Exception as e:  # no audio device etc. -> silent game
            print("Audio disabled:", e)

    def _sound(self, data):
        peak = max(1e-6, max(abs(v) for v in data))
        k = 30000 / peak if peak > 1 else 30000
        mono = array.array("h", (int(v * k) for v in data))
        if self.ch == 1:
            out = mono
        else:
            out = array.array("h", bytes(2 * len(mono) * self.ch))
            for c in range(self.ch):
                out[c::self.ch] = mono
        return pygame.mixer.Sound(buffer=out.tobytes())

    def _make_music(self):
        sr = self.rate
        beat = 60 / BPM
        n = int(sr * beat * 16)
        buf = [0.0] * n

        def add(start, dur, fn):
            i0 = int(start * sr)
            for i in range(min(int(dur * sr), n - i0)):
                buf[i0 + i] += fn(i / sr)

        rnd = random.Random(7)
        roots = [110.0, 87.31, 130.81, 98.0]
        chords = [(440, 523.25, 659.25), (349.23, 440, 523.25),
                  (523.25, 659.25, 783.99), (392, 493.88, 587.33)]
        for b in range(16):
            t0 = b * beat
            add(t0, 0.25, lambda t: 0.9 * math.exp(-t * 9) * math.sin(
                math.tau * (45 * t + 115 * (1 - math.exp(-t * 25)) / 25)))
            add(t0 + beat / 2, 0.05, lambda t: 0.22 * math.exp(-t * 70) * rnd.uniform(-1, 1))
            bar = b // 4
            for e in range(2):
                f = roots[bar] * (1 if e == 0 else 2)
                add(t0 + e * beat / 2, beat / 2,
                    lambda t, f=f: 0.20 * math.exp(-t * 7) * (1 if (t * f) % 1 < 0.5 else -1))
            for s in range(4):
                f = chords[bar][[0, 1, 2, 1][s]] * (2 if b % 4 == 3 and s >= 2 else 1)
                add(t0 + s * beat / 4, beat / 4 + 0.05,
                    lambda t, f=f: 0.14 * math.exp(-t * 12) * (4 * abs((t * f) % 1 - 0.5) - 1))
        return buf

    def _make_death(self):
        sr = self.rate
        rnd = random.Random(3)
        out = []
        for i in range(int(sr * 0.6)):
            t = i / sr
            out.append(math.exp(-t * 6) * (0.7 * rnd.uniform(-1, 1) +
                                           0.6 * math.sin(math.tau * (120 * t - 80 * t * t))))
        return out

    def _make_chirp(self, f0, f1, dur):
        sr = self.rate
        out, ph = [], 0.0
        for i in range(int(sr * dur)):
            t = i / dur / sr
            ph += (f0 + (f1 - f0) * t) / sr
            out.append(0.6 * (1 - t) * math.sin(math.tau * ph))
        return out

    def _make_win(self):
        sr = self.rate
        notes = [523.25, 659.25, 783.99, 1046.5, 783.99, 1046.5]
        out = [0.0] * int(sr * 1.4)
        for k, f in enumerate(notes):
            i0 = int(k * 0.11 * sr)
            for i in range(int(0.6 * sr)):
                if i0 + i >= len(out):
                    break
                t = i / sr
                out[i0 + i] += 0.35 * math.exp(-t * 5) * (4 * abs((t * f) % 1 - 0.5) - 1)
        return out

    def play(self, name):
        if self.ok:
            self.sfx[name].play()

    def start_music(self):
        if self.ok:
            self.music.stop()
            self.music.play(loops=-1)

    def stop_music(self, fade=300):
        if self.ok:
            self.music.fadeout(fade)


# ----------------------------------------------------------------------------
# Graphics assets
# ----------------------------------------------------------------------------
def make_cube_surface():
    s = pygame.Surface((TILE, TILE), pygame.SRCALPHA)
    dark = (12, 14, 28)
    pygame.draw.rect(s, dark, (0, 0, TILE, TILE), border_radius=6)
    pygame.draw.rect(s, P1, (3, 3, TILE - 6, TILE - 6), border_radius=5)
    pygame.draw.rect(s, dark, (11, 11, TILE - 22, TILE - 22), border_radius=4)
    pygame.draw.rect(s, P2, (14, 14, TILE - 28, TILE - 28), border_radius=3)
    pygame.draw.rect(s, dark, (17, 18, 5, 7))
    pygame.draw.rect(s, dark, (26, 18, 5, 7))
    pygame.draw.rect(s, dark, (18, 28, 12, 3))
    pygame.draw.rect(s, (255, 255, 255, 80), (5, 5, TILE - 10, 5), border_radius=3)
    return s


def make_line_glow():
    s = pygame.Surface((W, 60))
    for y in range(60):
        k = (1 - abs(y - 30) / 30) ** 2.2
        pygame.draw.line(s, scale_col((255, 255, 255), k), (0, y), (W, y))
    return s


# ----------------------------------------------------------------------------
# Game
# ----------------------------------------------------------------------------
class Game:
    def __init__(self):
        self.screen = pygame.display.set_mode((W, H))
        pygame.display.set_caption("Geo Dash")
        self.clock = pygame.time.Clock()
        self.level = Level(LEVEL_CHUNKS)
        self.demo_level = Level(DEMO_CHUNKS)
        self.audio = Audio()
        self.cube = make_cube_surface()
        self.line_glow = make_line_glow()
        self.fx = pygame.Surface((W, H))
        self.grad = pygame.Surface((1, 64))
        self.particles = Particles()
        self.rings = []
        rnd = random.Random(42)
        self.bg_squares = [(rnd.uniform(0, 2600), rnd.uniform(-40, GROUND_Y - 40),
                            rnd.uniform(40, 170), rnd.choice((0.12, 0.2, 0.3))) for _ in range(22)]
        self.stars = [(rnd.uniform(0, 2000), rnd.uniform(0, GROUND_Y), rnd.uniform(1, 2.5),
                       rnd.uniform(0.03, 0.08)) for _ in range(70)]
        self.best = 0
        self.attempts = 0
        self.t = 0
        self.shake = 0.0
        self.flash = 0.0
        self.music_t0 = pygame.time.get_ticks()
        self.need_release = False
        self.go_menu()

    # --------------------------------------------------------------- states
    def go_menu(self):
        self.state = "menu"
        self.demo = Player()
        self.particles.clear()
        self.rings.clear()
        self.attempts = 0
        self.audio.start_music()
        self.music_t0 = pygame.time.get_ticks()

    def start_attempt(self):
        self.state = "play"
        self.attempts += 1
        self.player = Player()
        self.particles.clear()
        self.rings.clear()
        self.jumps = 0
        self.frames = 0
        self.need_release = True
        self.new_best = False
        self.audio.start_music()
        self.music_t0 = pygame.time.get_ticks()

    def progress(self):
        return max(0.0, min(1.0, self.player.x / self.level.end_x))

    def die(self):
        self.state = "dead"
        self.state_t = 0
        cx, cy = self.player.center
        p = self.particles
        p.burst(cx, cy, 34, P1, speed=(3, 13), size=(4, 9), life=(35, 70), grav=0.35)
        p.burst(cx, cy, 18, P2, speed=(2, 10), size=(3, 7), life=(35, 70), grav=0.35)
        p.burst(cx, cy, 26, (255, 255, 255), speed=(4, 16), size=(4, 7), life=(15, 35),
                grav=0.0, glow=True, drag=0.9)
        self.rings.append(Ring(cx, cy, (255, 255, 255), speed=14, life=30, width=10))
        self.rings.append(Ring(cx, cy, P1, speed=9, life=40, width=6))
        self.shake = 18
        self.flash = 170
        self.audio.stop_music(200)
        self.audio.play("die")
        pct = int(self.progress() * 100)
        self.dead_pct = pct
        if pct > self.best:
            self.new_best = self.best > 0 or self.attempts > 1
            self.best = pct

    def win(self):
        self.state = "win"
        self.state_t = 0
        self.best = 100
        cx, cy = self.player.center
        self.particles.burst(cx, cy, 60, YELLOW, speed=(3, 15), size=(3, 8), life=(40, 80), grav=0.2)
        self.particles.burst(cx, cy, 30, (255, 255, 255), speed=(4, 14), size=(4, 8),
                             life=(20, 40), glow=True, drag=0.9)
        for i in range(3):
            self.rings.append(Ring(cx, cy, (255, 240, 160), speed=10 + i * 4, life=40 + i * 8))
        self.flash = 200
        self.shake = 8
        self.audio.stop_music(800)
        self.audio.play("win")
        self.win_cam = self.player.x - PLAYER_SCREEN_X

    # --------------------------------------------------------------- update
    def pulse(self):
        beats = (pygame.time.get_ticks() - self.music_t0) / 1000 * BPM / 60
        return math.exp(-(beats % 1) * 5)

    def handle_events(self, ev, player):
        cx, cy = player.center
        for e in ev:
            if e == "jump":
                self.jumps += 1
                self.particles.burst(cx, player.y + TILE, 6, P1, speed=(1, 3), size=(2, 5),
                                     life=(12, 22), grav=0.15, angle=-math.pi / 2, spread=2.4)
            elif e == "land":
                self.particles.burst(cx, player.y + TILE, 10, scale_col(P1, 0.9),
                                     speed=(1, 4), size=(2, 5), life=(12, 25), grav=0.2,
                                     angle=-math.pi / 2, spread=2.8)
                self.squash = 1.0
            elif isinstance(e, tuple):
                kind, o = e
                ox, oy = o.x + TILE / 2, (o.y + TILE - 6) if kind == "pad" else (o.y + TILE / 2)
                self.jumps += 1
                self.rings.append(Ring(ox, oy, YELLOW, speed=7, life=24, width=5))
                self.particles.burst(ox, oy, 18, YELLOW, speed=(2, 7), size=(2, 5),
                                     life=(15, 30), grav=0.1, glow=kind == "orb")
                self.audio.play(kind)

    def emit_trail(self, p):
        if p.on_ground:
            if self.t % 2 == 0:
                self.particles.add(p.x + 4, p.y + TILE - 3, random.uniform(-1.5, 0.5),
                                   random.uniform(-2.5, -0.5), random.randint(14, 24),
                                   random.uniform(3, 6), P1, grav=0.12)
        else:
            cx, cy = p.center
            self.particles.add(cx, cy, 0, 0, 16, 7, scale_col(P1, 0.8), glow=True, drag=1.0)

    def demo_autopilot(self):
        p = self.demo
        for o in self.demo_level.near(p.x, p.x + 3 * TILE):
            if o.kind in ("spike", "block") and o.y < p.y + TILE - 1 and o.y + TILE > p.y + 1:
                lo = 0 if o.kind == "spike" else 30   # blocks need an earlier jump
                if lo <= o.x - (p.x + TILE) <= lo + 26:
                    return True
        return False

    def update(self, hold, pressed):
        self.t += 1
        self.particles.update()
        self.rings = [r for r in self.rings if r.update()]
        self.shake *= 0.85
        self.flash = max(0.0, self.flash - 9)
        self.squash = getattr(self, "squash", 0.0) * 0.82

        if self.state == "menu":
            ev = self.demo.update(self.demo_level, self.demo_autopilot(), False)
            self.jumps = 0
            self.handle_events([e for e in ev if e == "land"], self.demo)
            self.emit_trail(self.demo)
            if self.demo.dead or self.demo.x > self.demo_level.length - 40 * TILE:
                self.demo = Player()
                self.particles.clear()
            if pressed:
                self.audio.play("click")
                self.attempts = 0
                self.start_attempt()

        elif self.state == "play":
            if self.need_release and not hold:
                self.need_release = False
            p = self.player
            ev = p.update(self.level, hold and not self.need_release, pressed)
            self.frames += 1
            if p.dead:
                self.die()
                return
            self.handle_events(ev, p)
            self.emit_trail(p)
            if p.x >= self.level.end_x:
                self.win()

        elif self.state == "dead":
            self.state_t += 1
            if pressed and self.state_t > 25:
                self.start_attempt()

        elif self.state == "win":
            self.state_t += 1
            if self.state_t % 9 == 0:   # fireworks
                x = self.win_cam + random.uniform(120, W - 120)
                y = random.uniform(60, 300)
                col = hsv(random.random(), 0.7, 1.0)
                self.particles.burst(x, y, 40, col, speed=(2, 7), size=(3, 6), life=(40, 70),
                                     grav=0.08, drag=0.95)
                self.particles.burst(x, y, 12, col, speed=(1, 5), size=(4, 7), life=(20, 40),
                                     glow=True, drag=0.9)
                self.rings.append(Ring(x, y, col, speed=6, life=25, width=3))
            if pressed and self.state_t > 50:
                self.attempts = 0
                self.start_attempt()

    # --------------------------------------------------------------- drawing
    def draw_background(self, hue, camx, pulse):
        top = hsv(hue, 0.75, 0.45)
        bot = hsv(hue + 0.07, 0.9, 0.10)
        for y in range(64):
            self.grad.set_at((0, y), lerp_col(top, bot, y / 63))
        self.screen.blit(pygame.transform.smoothscale(self.grad, (W, H)), (0, 0))

        for x, y, r, k in self.stars:
            sx = (x - camx * k) % 2000 - 20
            if sx < W:
                tw = 0.5 + 0.5 * math.sin(self.t * 0.05 + x)
                pygame.draw.circle(self.screen, lerp_col(top, (255, 255, 255), 0.25 + 0.35 * tw),
                                   (int(sx), int(y)), int(r))

        for x, y, s, depth in self.bg_squares:
            sx = (x - camx * depth) % 2600 - 200
            if sx > W + 10:
                continue
            size = s * (1 + 0.05 * pulse * depth * 3)
            base = lerp_col(top, bot, max(0, min(1, y / H)))
            col = lerp_col(base, (255, 255, 255), 0.05 + 0.25 * depth + 0.05 * pulse)
            rect = pygame.Rect(0, 0, size, size)
            rect.center = (sx, y)
            pygame.draw.rect(self.screen, col, rect, 2 + int(depth * 6), border_radius=4)

    def draw_ground(self, hue, camx, pulse, ox, oy):
        s = self.screen
        gy = GROUND_Y + oy
        dark = hsv(hue, 0.9, 0.13)
        tile = hsv(hue, 0.85, 0.22)
        pygame.draw.rect(s, dark, (0, gy, W, H - gy + 20))
        off = -(camx % 96)
        for x in range(int(off) - 96, W + 96, 96):
            pygame.draw.rect(s, tile, (x + ox + 3, gy + 6, 90, 90), 3, border_radius=4)
        glow = self.line_glow.copy()
        glow.fill(scale_col(hsv(hue, 0.4, 1.0), 0.45 + 0.4 * pulse), special_flags=pygame.BLEND_MULT)
        s.blit(glow, (0, gy - 30), special_flags=pygame.BLEND_ADD)
        pygame.draw.line(s, hsv(hue, 0.15, 1.0), (0, gy), (W, gy), 3)

    def draw_objects(self, level, camx, hue, pulse, ox, oy):
        s = self.screen
        accent = hsv(hue, 0.3, 1.0)
        fill = hsv(hue, 0.8, 0.08)
        inner = hsv(hue, 0.7, 0.32)
        for o in level.near(camx - TILE, camx + W + TILE):
            sx, sy = o.x - camx + ox, o.y + oy
            if o.kind == "block":
                pygame.draw.rect(s, fill, (sx, sy, TILE, TILE))
                pygame.draw.rect(s, inner, (sx + 9, sy + 9, TILE - 18, TILE - 18), 2)
                pygame.draw.rect(s, accent, (sx, sy, TILE, TILE), 2)
            elif o.kind == "spike":
                pts = [(sx + 4, sy + TILE), (sx + TILE / 2, sy + 3), (sx + TILE - 4, sy + TILE)]
                pygame.draw.polygon(s, fill, pts)
                pygame.draw.polygon(s, inner, [(sx + 14, sy + TILE - 4), (sx + TILE / 2, sy + 20),
                                               (sx + TILE - 14, sy + TILE - 4)], 2)
                pygame.draw.polygon(s, accent, pts, 2)
            elif o.kind == "pad":
                blit_glow(s, (sx + TILE / 2, sy + TILE - 4), 34 + 6 * pulse, scale_col(YELLOW, 0.8))
                pygame.draw.rect(s, YELLOW, (sx + 5, sy + TILE - 10, TILE - 10, 10),
                                 border_top_left_radius=10, border_top_right_radius=10)
                pygame.draw.rect(s, (255, 255, 230), (sx + 12, sy + TILE - 8, TILE - 24, 3),
                                 border_radius=2)
                if self.t % 6 == 0:
                    self.particles.add(o.x + random.uniform(8, TILE - 8), o.y + TILE - 8, 0,
                                       random.uniform(-2.5, -1), 22, 3, YELLOW, glow=True, drag=1.0)
            elif o.kind == "orb":
                c = (sx + TILE / 2, sy + TILE / 2)
                r = 14 + 3 * pulse
                blit_glow(s, c, 44 + 10 * pulse, scale_col(YELLOW, 0.9))
                pygame.draw.circle(s, YELLOW, c, r)
                pygame.draw.circle(s, (255, 255, 255), c, r, 3)
                pygame.draw.circle(s, (255, 250, 200), c, r * 0.4)
                ring = pygame.Rect(0, 0, (r + 9) * 2, (r + 9) * 2)
                ring.center = c
                for k in range(4):
                    a = self.t * 0.06 + k * math.pi / 2
                    pygame.draw.arc(s, YELLOW, ring, a, a + 0.9, 3)

    def draw_end_gate(self, camx, hue, ox, oy):
        sx = self.level.end_x + TILE - camx + ox
        if -100 < sx < W + 100:
            col = hsv(hue, 0.2, 1.0)
            for i in range(0, GROUND_Y, 24):
                blit_glow(self.screen, (sx, i + oy), 40, scale_col(col, 0.35))
            for i in range(0, GROUND_Y, 32):
                c = col if (i // 32 + self.t // 8) % 2 else hsv(hue, 0.6, 0.6)
                pygame.draw.rect(self.screen, c, (sx - 6, i + oy, 12, 30))

    def draw_player(self, p, camx, ox, oy):
        cx, cy = p.center
        sx, sy = cx - camx + ox, cy + oy
        blit_glow(self.screen, (sx, sy), 46, (40, 110, 60))
        img = pygame.transform.rotozoom(self.cube, p.angle, 1.0)
        if self.squash > 0.03:
            k = self.squash * 0.22
            w, h = img.get_size()
            img = pygame.transform.smoothscale(img, (int(w * (1 + k)), int(h * (1 - k))))
            rect = img.get_rect(midbottom=(sx, sy + TILE / 2 + (h - TILE) / 2))
        else:
            rect = img.get_rect(center=(sx, sy))
        self.screen.blit(img, rect)

    def draw_world(self, level, player, camx, hue, show_player=True):
        pulse = self.pulse()
        ox = random.uniform(-self.shake, self.shake) if self.shake > 0.5 else 0
        oy = random.uniform(-self.shake, self.shake) if self.shake > 0.5 else 0
        self.draw_background(hue, camx, pulse)
        self.draw_ground(hue, camx, pulse, ox, oy)
        if level is self.level:
            if self.state == "play" or self.state == "dead":
                draw_text(self.screen, f"Attempt {self.attempts}", 44, (255, 255, 255),
                          (5 * TILE - camx + ox, 170 + oy))
            self.draw_end_gate(camx, hue, ox, oy)
        self.draw_objects(level, camx, hue, pulse, ox, oy)
        self.fx.fill((0, 0, 0))
        self.particles.draw(self.screen, self.fx, camx, ox, oy)
        if show_player:
            self.draw_player(player, camx, ox, oy)
        for r in self.rings:
            r.draw(self.fx, camx, ox, oy)
        self.screen.blit(self.fx, (0, 0), special_flags=pygame.BLEND_ADD)

    def draw_progress(self, frac, hue):
        bw, bh = 420, 14
        x, y = (W - bw) // 2, 16
        pygame.draw.rect(self.screen, (0, 0, 0), (x - 3, y - 3, bw + 6, bh + 6), border_radius=10)
        pygame.draw.rect(self.screen, (40, 40, 60), (x, y, bw, bh), border_radius=8)
        if frac > 0:
            pygame.draw.rect(self.screen, hsv(hue + 0.3, 0.6, 1.0), (x, y, max(bh, bw * frac), bh),
                             border_radius=8)
        draw_text(self.screen, f"{int(frac * 100)}%", 20, (255, 255, 255), (x + bw + 40, y + bh // 2))

    def draw_overlay(self, a):
        ov = pygame.Surface((W, H), pygame.SRCALPHA)
        ov.fill((0, 0, 0, int(130 * a)))
        self.screen.blit(ov, (0, 0))
        panel = pygame.Surface((560, 320), pygame.SRCALPHA)
        pygame.draw.rect(panel, (12, 12, 26, int(225 * a)), panel.get_rect(), border_radius=22)
        pygame.draw.rect(panel, (255, 255, 255, int(70 * a)), panel.get_rect(), 3, border_radius=22)
        y_off = (1 - ease_out_back(a)) * 60
        self.screen.blit(panel, ((W - 560) // 2, 120 + y_off))
        return y_off

    def draw_menu(self):
        hue = 0.62 + 0.08 * math.sin(self.t * 0.004)
        camx = self.demo.x - PLAYER_SCREEN_X
        self.draw_world(self.demo_level, self.demo, camx, hue)
        pulse = self.pulse()

        title = "GEO DASH"
        total = sum(font(86).size(ch)[0] for ch in title)
        x = (W - total) / 2
        for i, ch in enumerate(title):
            w = font(86).size(ch)[0]
            bob = math.sin(self.t * 0.07 + i * 0.6) * 8
            col = hsv(hue + 0.3 + i * 0.04, 0.55, 1.0)
            if ch != " ":
                blit_glow(self.screen, (x + w / 2, 125 + bob), 50, scale_col(col, 0.35))
            draw_text(self.screen, ch, 86, col, (x + w / 2, 120 + bob))
            x += w
        draw_text(self.screen, "a tiny rhythm runner", 20, (220, 230, 255), (W // 2, 188))

        s = 1 + 0.08 * pulse
        r = int(52 * s)
        c = (W // 2, 285)
        blit_glow(self.screen, c, int(r * 2), scale_col(P1, 0.5))
        pygame.draw.circle(self.screen, (10, 12, 24), c, r + 6)
        pygame.draw.circle(self.screen, P1, c, r)
        pygame.draw.circle(self.screen, (255, 255, 255), c, r, 4)
        tri = [(c[0] - r * 0.3, c[1] - r * 0.45), (c[0] - r * 0.3, c[1] + r * 0.45),
               (c[0] + r * 0.5, c[1])]
        pygame.draw.polygon(self.screen, (10, 12, 24), tri)

        if (self.t // 30) % 2 == 0:
            draw_text(self.screen, "press SPACE or CLICK to play", 22, (255, 255, 255), (W // 2, 370))
        draw_text(self.screen, "SPACE / UP / CLICK = jump    hold to keep jumping    ESC = quit",
                  14, (200, 210, 240), (W // 2, H - 22))
        if self.best:
            draw_text(self.screen, f"BEST  {self.best}%", 20, YELLOW, (W - 20, 24), anchor="midright")

    def draw_play(self):
        frac = self.progress()
        hue = 0.6 + 0.48 * frac
        camx = self.player.x - PLAYER_SCREEN_X
        self.draw_world(self.level, self.player, camx, hue, show_player=self.state == "play")
        self.draw_progress(frac, hue)
        return hue

    def draw_dead(self):
        hue = self.draw_play()
        a = max(0.0, min(1.0, (self.state_t - 20) / 18))
        if a <= 0:
            return
        y = self.draw_overlay(a)
        pop = ease_out_back(a)
        draw_text(self.screen, "CRASHED!", 64, (255, 80, 90), (W // 2, 175 + y), scale=max(0.01, pop))
        bw, bh = 380, 22
        bx, by = (W - bw) // 2, 235 + y
        pygame.draw.rect(self.screen, (40, 40, 60), (bx, by, bw, bh), border_radius=11)
        fill = bw * self.dead_pct / 100 * min(1.0, a * 1.2)
        if fill > 0:
            pygame.draw.rect(self.screen, hsv(hue + 0.3, 0.6, 1.0), (bx, by, max(bh, fill), bh),
                             border_radius=11)
        draw_text(self.screen, f"{self.dead_pct}%", 28, (255, 255, 255), (W // 2, by + 50))
        info = f"Attempt {self.attempts}      Best {self.best}%"
        draw_text(self.screen, info, 20, (200, 210, 240), (W // 2, by + 95))
        if self.new_best and self.dead_pct == self.best:
            draw_text(self.screen, "NEW BEST!", 22, YELLOW, (W // 2 + 200, 150 + y),
                      scale=1 + 0.1 * math.sin(self.t * 0.2))
        if self.state_t > 25:
            draw_text(self.screen, "SPACE  retry          ESC  menu", 18, (255, 255, 255),
                      (W // 2, by + 160))

    def draw_win(self):
        hue = 0.6 + 0.48
        self.draw_world(self.level, self.player, self.win_cam, hue, show_player=False)
        a = max(0.0, min(1.0, (self.state_t - 30) / 20))
        if a <= 0:
            return
        y = self.draw_overlay(a)
        pop = ease_out_back(a)
        blit_glow(self.screen, (W // 2, 180 + y), 120, (90, 70, 10))
        draw_text(self.screen, "LEVEL COMPLETE!", 44, YELLOW, (W // 2, 180 + y), scale=max(0.01, pop))
        secs = self.frames / FPS
        stats = [f"Attempts   {self.attempts}", f"Jumps   {self.jumps}",
                 f"Time   {int(secs // 60)}:{secs % 60:04.1f}"]
        for i, line in enumerate(stats):
            draw_text(self.screen, line, 24, (230, 235, 255), (W // 2, 250 + i * 38 + y))
        if self.state_t > 50:
            draw_text(self.screen, "SPACE  play again          ESC  menu", 18, (255, 255, 255),
                      (W // 2, 395 + y))

    def draw(self):
        if self.state == "menu":
            self.draw_menu()
        elif self.state == "play":
            self.draw_play()
        elif self.state == "dead":
            self.draw_dead()
        elif self.state == "win":
            self.draw_win()
        if self.flash > 0:
            fl = pygame.Surface((W, H))
            fl.fill((255, 255, 255))
            fl.set_alpha(int(self.flash))
            self.screen.blit(fl, (0, 0))

    # --------------------------------------------------------------- loop
    def run(self):
        while True:
            self.clock.tick(FPS)
            pressed = False
            for e in pygame.event.get():
                if e.type == pygame.QUIT:
                    return
                if e.type == pygame.KEYDOWN:
                    if e.key == pygame.K_ESCAPE:
                        if self.state == "menu":
                            return
                        self.go_menu()
                    elif e.key in JUMP_KEYS:
                        pressed = True
                elif e.type == pygame.MOUSEBUTTONDOWN and e.button == 1:
                    pressed = True
            keys = pygame.key.get_pressed()
            hold = any(keys[k] for k in JUMP_KEYS) or pygame.mouse.get_pressed()[0]
            self.update(hold, pressed)
            self.draw()
            pygame.display.flip()


def main():
    pygame.mixer.pre_init(22050, -16, 2, 512)
    pygame.init()
    try:
        Game().run()
    finally:
        pygame.quit()
    sys.exit()


if __name__ == "__main__":
    main()
