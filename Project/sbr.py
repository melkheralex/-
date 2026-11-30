import pygame, sys, os, random, math, array, textwrap

pygame.init()
pygame.mixer.init(22050, -16, 2)
W, H, SW, SH, FPS = 800, 600, 180, 135, 60
screen = pygame.display.set_mode((W, H))
pygame.display.set_caption("SteelBallRunGame")
clock = pygame.time.Clock()

QUOTES = [
    "«Настоящий провал — это забыть дух первооткрывательства. Избегать невзгод, проверяющих нас на прочность.»",
    "«Людям вечно приходится идти на жертвы ради своего же блага.»",
    "«Люди не могут двигаться вперёд, пока не пожертвуют чем-либо.»",
    "«Каждый человек должен хранить в своём сердце карту — путь, ведущий его через дебри жизни.»",
    "«Поистине, это был окольный путь...»\n«В моём сердце и действиях нет ни единого пятна сомнения… Всё это — „Справедливость“»",
]

if os.path.exists("sound.mp3"):
    pygame.mixer.music.load("sound.mp3")
    pygame.mixer.music.set_volume(0.15)
    pygame.mixer.music.play(-1)

hoof = pygame.mixer.Sound("gal.mp3") if os.path.exists("gal.mp3") else None

def tone(fn, dur):
    sr = 22050
    buf = array.array("h", [int(fn(i / sr) * 15000 * (1 - (i / sr) / dur)) for i in range(int(sr * dur)) for _ in range(2)])
    return pygame.mixer.Sound(buf)

snd_coin = tone(lambda t: math.sin(2 * math.pi * 987.77 * t), 0.12)
snd_shoot = tone(lambda t: math.sin(2 * math.pi * (600 * (1 - t / 0.08)) * t), 0.08)

def fnt(sz):
    try: return pygame.font.SysFont("Arial", sz, bold=True)
    except Exception: return pygame.font.Font(None, sz)

font, big_font, q_font = fnt(26), fnt(56), fnt(22)

def img(name, w, h, col=(178, 34, 34), circ=False):
    if os.path.exists(name):
        return pygame.transform.smoothscale(pygame.image.load(name).convert_alpha(), (w, h))
    s = pygame.Surface((w, h), pygame.SRCALPHA)
    pygame.draw.circle(s, col, (w // 2, h // 2), min(w, h) // 2) if circ else pygame.draw.ellipse(s, col, (10, 30, w - 20, h - 60))
    return s

bg = img("desert.jpg", W, H, (218, 165, 32))
frames = [img(f"{i}.png", SW, SH) for i in range(1, 17)]
h1_img, h2_img = img("horse1.png", SW, SH), img("horse2.png", SW, SH)
ball_img, eb_img = img("steelball.png", 28, 28, (50, 205, 50), True), img("bullet.png", 18, 18, (180, 0, 0), True)

class Coin:
    def __init__(self, x, y):
        self.x, self.y, self.off = x, y, random.random() * 6.28
    def draw(self, s, fc):
        dy = int(math.sin(fc * 0.1 + self.off) * 3)
        pygame.draw.circle(s, (218, 165, 32), (int(self.x), int(self.y + dy)), 12)
        pygame.draw.circle(s, (255, 215, 0), (int(self.x), int(self.y + dy)), 10)
        s.blit(font.render("$", True, (139, 69, 19)), (self.x - 5, self.y + dy - 12))

class Horse1:
    def __init__(self): self.respawn()
    def respawn(self):
        self.x, self.y = random.randint(150, W - 150), random.randint(150, H - 150)
        self.dx, self.dy = random.choice([-3, 3]), random.choice([-2, 2])
        self.t, self.state, self.rt = random.randint(30, 90), "alive", 0
    def update(self, px, py):
        if self.state == "respawning":
            self.rt -= 1
            if self.rt <= 0: self.respawn()
            return None
        self.x += self.dx; self.y += self.dy
        if self.x < SW // 2 or self.x > W - SW // 2: self.dx *= -1
        if self.y < SH // 2 + 100 or self.y > H - SH // 2: self.dy *= -1
        self.t -= 1
        if self.t <= 0:
            self.t = random.randint(60, 120)
            a = math.atan2(py - self.y, px - self.x)
            return {"x": self.x, "y": self.y, "dx": math.cos(a) * 5, "dy": math.sin(a) * 5}
        return None
    def draw(self, s):
        if self.state == "alive":
            s.blit(pygame.transform.flip(h1_img, self.dx < 0, False), (int(self.x - SW // 2), int(self.y - SH // 2)))

class Horse2:
    def __init__(self): self.active, self.t = False, random.randint(300, 600)
    def update(self):
        if not self.active:
            self.t -= 1
            if self.t <= 0:
                self.active, self.y = True, random.choice([100, H - 100])
                self.x, self.dx = (-100, 7) if random.choice([True, False]) else (W + 100, -7)
        else:
            self.x += self.dx
            if self.x < -150 or self.x > W + 150:
                self.active, self.t = False, random.randint(400, 800)
    def draw(self, s):
        if self.active:
            s.blit(pygame.transform.flip(h2_img, self.dx < 0, False), (int(self.x - SW // 2), int(self.y - SH // 2)))

def txt(s, t, f, col, pos, center=False):
    sh, tx = f.render(t, True, (0, 0, 0)), f.render(t, True, col)
    s.blit(sh, sh.get_rect(center=(pos[0] + 2, pos[1] + 2)) if center else (pos[0] + 2, pos[1] + 2))
    s.blit(tx, tx.get_rect(center=pos) if center else pos)

btn = pygame.Rect(W // 2 - 130, H - 125, 260, 56)
def draw_btn(s):
    pygame.draw.rect(s, (30, 30, 30), btn.move(3, 3), border_radius=10)
    pygame.draw.rect(s, (218, 165, 32), btn, border_radius=10)
    pygame.draw.rect(s, (255, 240, 180), btn, 3, border_radius=10)
    lbl = font.render("Участвовать", True, (25, 15, 5))
    s.blit(lbl, lbl.get_rect(center=btn.center))

def new_game():
    return {"score": 0, "money": 0, "hp": 3, "inv": 0, "x": 400.0, "y": 300.0, "dir": 1, "af": 0.0,
            "move": False, "pb": [], "eb": [], "coins": [], "en": [Horse1() for _ in range(3)], "h2": Horse2()}

state, quote, g, fc = "menu", "", new_game(), 0

while True:
    fc += 1
    for e in pygame.event.get():
        if e.type == pygame.QUIT:
            if hoof: hoof.stop()
            pygame.quit(); sys.exit()
        if e.type == pygame.MOUSEBUTTONDOWN and e.button == 1 and state in ("menu", "dead") and btn.collidepoint(e.pos):
            g, state = new_game(), "playing"
        elif e.type == pygame.KEYDOWN and state == "playing" and e.key == pygame.K_SPACE:
            g["pb"].append({"x": g["x"], "y": g["y"], "dx": 15 * g["dir"], "ang": 0.0})
            snd_shoot.play()

    screen.blit(bg, (0, 0))
    if state == "menu":
        txt(screen, "Steel Ball Run", big_font, (255, 215, 0), (W // 2, 160), True)
        draw_btn(screen)
    elif state == "playing":
        k = pygame.key.get_pressed()
        spd = 9 if (k[pygame.K_LSHIFT] or k[pygame.K_RSHIFT]) else 5
        dx = spd * ((k[pygame.K_RIGHT] or k[pygame.K_d]) - (k[pygame.K_LEFT] or k[pygame.K_a]))
        dy = spd * ((k[pygame.K_DOWN] or k[pygame.K_s]) - (k[pygame.K_UP] or k[pygame.K_w]))
        if dx: g["dir"] = 1 if dx > 0 else -1
        g["x"] = max(SW // 2, min(W - SW // 2, g["x"] + dx))
        g["y"] = max(SH // 2 + 100, min(H - SH // 2, g["y"] + dy))

        mv = bool(dx or dy)
        if mv:
            g["af"] += 0.5 if spd == 9 else 0.3
            if not g["move"] and hoof: hoof.play(loops=-1)
        else:
            g["af"] = 0
            if g["move"] and hoof: hoof.stop()
        g["move"] = mv
        if g["inv"]: g["inv"] -= 1

        for b in g["pb"][:]:
            b["x"] += b["dx"]; b["ang"] -= 28 * g["dir"]
            if not (0 <= b["x"] <= W): g["pb"].remove(b)

        for en in g["en"]:
            eb = en.update(g["x"], g["y"])
            if eb: g["eb"].append(eb)

        for eb in g["eb"][:]:
            eb["x"] += eb["dx"]; eb["y"] += eb["dy"]
            if not (0 <= eb["x"] <= W and 0 <= eb["y"] <= H):
                g["eb"].remove(eb); continue
            if not g["inv"] and abs(eb["x"] - g["x"]) < 32 and abs(eb["y"] - g["y"]) < 28:
                g["eb"].remove(eb); g["hp"] -= 1; g["inv"] = 45
                if g["hp"] <= 0:
                    if hoof: hoof.stop()
                    quote, state = random.choice(QUOTES), "dead"; break

        if state == "playing":
            g["h2"].update()
            for b in g["pb"][:]:
                for en in g["en"]:
                    if en.state == "alive" and abs(b["x"] - en.x) < 40 and abs(b["y"] - en.y) < 30:
                        g["pb"].remove(b); g["score"] += 1; g["coins"].append(Coin(en.x, en.y))
                        en.state, en.rt = "respawning", 180; break
            for c in g["coins"][:]:
                if math.hypot(g["x"] - c.x, g["y"] - c.y) < 45:
                    g["money"] += 10; g["coins"].remove(c); snd_coin.play()

            for c in g["coins"]: c.draw(screen, fc)
            for en in g["en"]: en.draw(screen)
            g["h2"].draw(screen)
            for b in g["pb"]:
                rot = pygame.transform.rotate(ball_img, b["ang"])
                screen.blit(rot, rot.get_rect(center=(int(b["x"]), int(b["y"]))))
            for eb in g["eb"]:
                screen.blit(eb_img, eb_img.get_rect(center=(int(eb["x"]), int(eb["y"]))))
            if g["inv"] % 6 < 4:
                screen.blit(pygame.transform.flip(frames[int(g["af"]) % len(frames)], g["dir"] == -1, False),
                            (int(g["x"] - SW // 2), int(g["y"] - SH // 2)))
            for label, col, py in [(f"Убийств: {g['score']}", (255, 255, 255), 15),
                                   (f"Деньги: ${g['money']}", (255, 215, 0), 45),
                                   (f"ХП: {g['hp']} / 3", (255, 90, 90), 75)]:
                txt(screen, label, font, col, (20, py))
    else:
        ov = pygame.Surface((W, H), pygame.SRCALPHA); ov.fill((0, 0, 0, 120)); screen.blit(ov, (0, 0))
        txt(screen, "Вас убили", big_font, (230, 50, 50), (W // 2, 110), True)
        lines = [ln for p in quote.split("\n") for ln in (textwrap.wrap(p, 54) or [""])]
        for i, ln in enumerate(lines):
            txt(screen, ln, q_font, (255, 245, 210), (W // 2, 200 + i * 30), True)
        draw_btn(screen)

    pygame.display.flip(); clock.tick(FPS)