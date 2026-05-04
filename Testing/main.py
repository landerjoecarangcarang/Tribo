import pygame
import random
import sys
import math
import string

pygame.init()
pygame.mixer.init()

# ================= SOUNDS =================
shoot_sound = pygame.mixer.Sound("Laser Gun Sound Effect.mp3")
boss_music = "Space Battle  Combat Music for boss.mp3"
bg_music = "Space Shooter Template Music.mp3"

# play normal background music
pygame.mixer.music.load(bg_music)
pygame.mixer.music.set_volume(0.5)
pygame.mixer.music.play(-1)  # loop forever

WIDTH, HEIGHT = 1920, 1080
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Cosmic Dr t")
clock = pygame.time.Clock()


ship_images = [
    pygame.transform.scale(pygame.image.load("ship1.png").convert_alpha(), (160, 160)),
    pygame.transform.scale(pygame.image.load("ship2.png").convert_alpha(), (160, 160))
]

boss_frames = [
    pygame.transform.scale(pygame.image.load("Boss_1.png").convert_alpha(), (400, 400)),
    pygame.transform.scale(pygame.image.load("Boss_2.png").convert_alpha(), (400, 400)),
    pygame.transform.scale(pygame.image.load("Boss_3.png").convert_alpha(), (400, 400)),
    pygame.transform.scale(pygame.image.load("Boss_4.png").convert_alpha(), (400, 400)),
]

asteroid_sheet = pygame.image.load("AsteroidAnimation_0.png").convert_alpha()

FRAME_WIDTH = asteroid_sheet.get_width() // 4
FRAME_HEIGHT = asteroid_sheet.get_height()

asteroid_frames = []
for i in range(4):
    frame = pygame.Surface((FRAME_WIDTH, FRAME_HEIGHT), pygame.SRCALPHA)
    frame.blit(asteroid_sheet, (0, 0), (i * FRAME_WIDTH, 0, FRAME_WIDTH, FRAME_HEIGHT))
    asteroid_frames.append(pygame.transform.scale(frame, (100, 100)))

restart_img = pygame.transform.scale(pygame.image.load("restart.png"), (200, 80))
exit_img = pygame.transform.scale(pygame.image.load("exit.png"), (200, 80))
trophy_img = pygame.transform.scale(pygame.image.load("New_Highest.png"), (140, 140))

bullet_img = pygame.transform.scale(
    pygame.image.load("Player_Bullet.png").convert_alpha(),
    (75, 180)
)

font_big = pygame.font.SysFont("font/pokemon-emerald.ttf", 96)
font = pygame.font.SysFont("font/pokemon-emerald.ttf", 48)

star_anim_frames = [
    pygame.transform.scale(pygame.image.load("star1.png").convert_alpha(), (128, 128)),
    pygame.transform.scale(pygame.image.load("star2.png").convert_alpha(), (128, 128)),
    pygame.transform.scale(pygame.image.load("star3.png").convert_alpha(), (128, 128))
]

class ScrambleText:
    def __init__(self, text, font, pos):
        self.text = text
        self.font = font
        self.pos = pos

        self.original = list(text)

        self.display = [
            random.choice(string.ascii_letters + "!@#$%&*")
            if c != " " else " "
            for c in text
        ]

        self.locked = [False] * len(text)

        self.mode = "scramble"  
        self.timer = 0
        self.reveal_index = 0

        # 🔧 CONTROLS (Careful with this)
        self.scramble_speed = 0.10
        self.reveal_speed = 0.20     
    def start_delete(self):
        self.mode = "delete"

    def update(self, dt):
        self.timer += dt


        if self.mode == "scramble":


            if self.timer > self.scramble_speed:
                self.timer = 0

                for i in range(len(self.display)):
                    if not self.locked[i] and self.original[i] != " ":
                        if random.random() < 0.5:  # less chaotic than before
                            self.display[i] = random.choice(
                                string.ascii_letters + "!@#$%&*"
                            )


                if self.reveal_index < len(self.original):
                    if self.original[self.reveal_index] != " ":
                        self.display[self.reveal_index] = self.original[self.reveal_index]
                        self.locked[self.reveal_index] = True

                    self.reveal_index += 1

                else:
                    self.mode = "done"


        elif self.mode == "delete":
            if self.timer > 0.03:
                self.timer = 0
                if len(self.display) > 0:
                    self.display.pop()
                    self.locked.pop()
                else:
                    self.mode = "hidden"

    def draw(self, surface, color=(0, 255, 255)):
        if self.mode == "hidden":
            return

        text_str = "".join(self.display)

        base = self.font.render(text_str, True, color)
        glow1 = self.font.render(text_str, True, (0, 180, 255))
        glow2 = self.font.render(text_str, True, (0, 80, 255))

        offset_x = random.randint(-1, 1)
        offset_y = random.randint(-1, 1)

        rect = base.get_rect(center=(self.pos[0] + offset_x, self.pos[1] + offset_y))

        surface.blit(glow2, rect.move(2, 2))
        surface.blit(glow1, rect.move(-2, -2))
        surface.blit(base, rect)

# ================= BACKGROUND =================

class Star:
    def __init__(self, layer):
        self.layer = layer
        self.reset()

    def reset(self):
        self.x = random.randint(0, WIDTH)
        self.y = random.randint(0, HEIGHT)
        self.size = random.randint(1, 3)
        self.twinkle = random.uniform(0, math.pi * 2)

        if self.layer == 0:
            self.speed = random.uniform(10, 30)
            self.brightness = random.randint(80, 140)
        elif self.layer == 1:
            self.speed = random.uniform(30, 80)
            self.brightness = random.randint(140, 200)
        else:
            self.speed = random.uniform(80, 160)
            self.brightness = random.randint(200, 255)

    def update(self, dt):
        self.y += self.speed * dt
        self.twinkle += dt * 5

        if self.y > HEIGHT:
            self.y = -10
            self.x = random.randint(0, WIDTH)

    def draw(self):
        flicker = (math.sin(self.twinkle) + 1) * 0.5
        b = int(self.brightness * (0.5 + flicker * 0.5))
        pygame.draw.rect(screen, (b, b, b), (self.x, self.y, self.size, self.size))


class AnimatedStar:
    def __init__(self):
        self.x = random.randint(0, WIDTH)
        self.y = random.randint(0, HEIGHT)
        self.speed = random.uniform(30, 120)
        self.frame = random.randint(0, 2)
        self.timer = 0

    def update(self, dt):
        self.y += self.speed * dt
        self.timer += dt

        if self.timer > 0.15:
            self.frame = (self.frame + 1) % len(star_anim_frames)
            self.timer = 0

        if self.y > HEIGHT:
            self.y = -128
            self.x = random.randint(0, WIDTH)

    def draw(self):
        screen.blit(star_anim_frames[self.frame], (self.x, self.y))


class ShootingStar:
    def __init__(self):
        self.reset()

    def reset(self):
        self.x = random.randint(0, WIDTH)
        self.y = random.randint(-HEIGHT, 0)
        self.speed_x = random.uniform(400, 800)
        self.speed_y = random.uniform(200, 500)
        self.length = random.randint(80, 160)

    def update(self, dt):
        self.x += self.speed_x * dt
        self.y += self.speed_y * dt

        if self.x > WIDTH or self.y > HEIGHT:
            self.reset()

    def draw(self):
        pygame.draw.line(
            screen,
            (255, 255, 255),
            (self.x, self.y),
            (self.x - self.length * 0.5, self.y - self.length * 0.5),
            2
        )


stars = [Star(i % 3) for i in range(200)]
animated_stars = [AnimatedStar() for _ in range(25)]
shooting_stars = [ShootingStar() for _ in range(3)]


def draw_bg(dt):
    screen.fill((5, 6, 18))

    for s in stars:
        s.update(dt)
        s.draw()

    for a in animated_stars:
        a.update(dt)
        a.draw()

    for s in shooting_stars:
        s.update(dt)
        s.draw()

# ================= GAME OBJECTS =================
class Bullet:
    def __init__(self, x, y):
        self.rect = bullet_img.get_rect(center=(x, y))
        self.speed = 900

    def update(self, dt):
        self.rect.y -= self.speed * dt

    def draw(self):
        screen.blit(bullet_img, self.rect)

    def off_screen(self):
        return self.rect.bottom < 0

class Asteroid:
    def __init__(self, speed):
        self.rect = pygame.Rect(random.randint(0, WIDTH-100), -120, 100, 100)
        self.speed = speed
        self.frame = 0

    def update(self, dt):
        self.rect.y += self.speed * dt
        self.frame += 10 * dt

    def draw(self):
        img = asteroid_frames[int(self.frame) % 4]
        screen.blit(img, self.rect)

    def off_screen(self):
        return self.rect.top > HEIGHT


class Laser:
    def __init__(self, x, y, dx, dy):
        self.rect = pygame.Rect(x, y, 6, 25)
        self.dx = dx
        self.dy = dy
        self.speed = 650

    def update(self, dt):
        self.rect.x += self.dx * self.speed * dt
        self.rect.y += self.dy * self.speed * dt

    def draw(self):
        pygame.draw.rect(screen, (255, 0, 0), self.rect)

    def off_screen(self):
        return self.rect.top > HEIGHT


class Boss:
    def __init__(self, level):
        self.frames = boss_frames
        self.index = 0
        self.timer = 0

        self.image = self.frames[0]
        self.rect = self.image.get_rect(center=(WIDTH//2, 200))

        self.hp = 1000
        self.max_hp = 1000
        self.level = level

    def update(self, dt, player):
        self.timer += dt

        # animation
        if self.timer > 0.2:
            self.index = (self.index + 1) % len(self.frames)
            self.timer = 0

        self.image = self.frames[self.index]

        # slight movement
        self.rect.x += math.sin(pygame.time.get_ticks() * 0.001) * 2
        self.rect.x = max(0, min(WIDTH - self.rect.width, self.rect.x))

        # attack logic (UNCHANGED)
        fire_rate = max(0.35, 1.2 - self.level * 0.05)

        if not hasattr(self, "attack_timer"):
            self.attack_timer = 0

        self.attack_timer += dt

        if self.attack_timer >= fire_rate:
            self.attack_timer = 0

            if self.level < 10:
                boss_lasers.append(Laser(self.rect.centerx, self.rect.bottom, 0, 1))

            elif self.level < 20:
                boss_lasers.append(Laser(self.rect.centerx, self.rect.bottom, -0.25, 1))
                boss_lasers.append(Laser(self.rect.centerx, self.rect.bottom, 0.25, 1))

            else:
                dx = player.rect.centerx - self.rect.centerx
                dy = player.rect.centery - self.rect.centery
                dist = math.hypot(dx, dy)
                dx /= dist
                dy /= dist

                for _ in range(3):
                    boss_lasers.append(Laser(self.rect.centerx, self.rect.bottom, dx, dy))

    def draw(self):
        # draw boss sprite
        screen.blit(self.image, self.rect)

        # ================= HP BAR =================
        bar_width = 500
        bar_height = 18

        ratio = self.hp / self.max_hp

        # background (red)
        pygame.draw.rect(
            screen,
            (200, 0, 0),
            (WIDTH//2 - bar_width//2, 40, bar_width, bar_height)
        )

        # health (green)
        pygame.draw.rect(
            screen,
            (0, 255, 0),
            (WIDTH//2 - bar_width//2, 40, bar_width * ratio, bar_height)
        )

        # border
        pygame.draw.rect(
            screen,
            (255, 255, 255),
            (WIDTH//2 - bar_width//2, 40, bar_width, bar_height),
            2
        )


class Player:
    def __init__(self):
        self.img = random.choice(ship_images)
        self.rect = self.img.get_rect(center=(WIDTH // 2, HEIGHT - 180))
        self.speed = 700

        self.lives = 3

        self.shoot_timer = 0
        self.shoot_delay = 0.15 

    def update(self, dt, keys):
        # movement
        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            self.rect.x -= self.speed * dt
        if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            self.rect.x += self.speed * dt

        self.rect.x = max(0, min(WIDTH - self.rect.width, self.rect.x))

        
        self.shoot_timer += dt
        if self.shoot_timer >= self.shoot_delay:
            self.shoot()
            self.shoot_timer = 0

    def shoot(self):
        bullets.append(Bullet(self.rect.centerx, self.rect.top))
        shoot_sound.play()

    def draw(self):
        screen.blit(self.img, self.rect)

# ================= GAME STATE =================
player = Player()
asteroids = []
bullets = []
boss_lasers = []

boss = None
boss_active = False
boss_level_spawned = None

level = 1
level_timer = 0

score = 0
high_score = 0
new_high = False

spawn_timer = 0

MENU, PLAYING, GAME_OVER = 0, 1, 2
state = MENU

menu_title = ScrambleText("Welcome to COSMIC DRIFT", font_big, (WIDTH//2, 400))
menu_press = ScrambleText("Press SPACE to start", font, (WIDTH//2, 500))

game_over_text = ScrambleText("GAME OVER", font_big, (WIDTH//2, 300))

def reset():
    global player, asteroids, bullets, boss_lasers, boss, boss_active
    global level, level_timer, score

    player = Player()
    asteroids = []
    bullets = []
    boss_lasers = []
    boss = None
    boss_active = False
    level = 1
    level_timer = 0
    score = 0


# ================= MAIN LOOP =================
while True:
    dt = clock.tick(60) / 1000
    keys = pygame.key.get_pressed()
    mx, my = pygame.mouse.get_pos()
    click = pygame.mouse.get_pressed()[0]

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            sys.exit()

        if event.type == pygame.KEYDOWN:
            if state == MENU and event.key == pygame.K_SPACE:
                menu_title.start_delete()
                menu_press.start_delete()
                state = PLAYING
                reset()


    draw_bg(dt)
    menu_title.update(dt)
    menu_press.update(dt)
    game_over_text.update(dt)

    if state == MENU:
        menu_title.draw(screen, (255,255,255))
        menu_press.draw(screen, (200,200,200))

    elif state == PLAYING:

        
        # ================= LEVEL SYSTEM (LOCKED DURING BOSS) =================
        if not boss_active:
            level_timer += dt
            if level_timer >= 10:
                level += 1
                level_timer = 0

        # ================= BOSS SPAWN =================
        if level % 5 == 0 and not boss_active and boss_level_spawned != level:
            boss = Boss(level)
            boss_active = True
            boss_level_spawned = level
            asteroids.clear()

            pygame.mixer.music.stop()
            pygame.mixer.music.load(boss_music)
            pygame.mixer.music.play(-1)

        # ================= SPAWN =================
        spawn_timer += dt
        if spawn_timer > 0.6 and not boss_active:
            asteroids.append(Asteroid(300 + level * 20))
            spawn_timer = 0

        player.update(dt, keys)

        # ================= BULLETS =================
        for b in bullets[:]:
            b.update(dt)
            if b.off_screen():
                bullets.remove(b)

        # ================= ASTEROIDS =================
        for a in asteroids[:]:
            a.update(dt)

            if a.rect.colliderect(player.rect):
                player.lives -= 1
                asteroids.remove(a)

                if player.lives <= 0:
                    state = GAME_OVER

            if a.off_screen():
                asteroids.remove(a)

        # ================= BOSS =================
        if boss_active and boss:
            boss.update(dt, player)
            boss.draw()

            if boss.hp <= 0:
                boss_active = False
                boss = None
                level += 1

            pygame.mixer.music.stop()
            pygame.mixer.music.load(bg_music)
            pygame.mixer.music.play(-1)

        # ================= LASERS =================
        for l in boss_lasers[:]:
            l.update(dt)
            l.draw()

            if l.rect.colliderect(player.rect):
                player.lives -= 1
                boss_lasers.remove(l)

                if player.lives <= 0:
                    state = GAME_OVER

            elif l.off_screen():
                boss_lasers.remove(l)

        # ================= BULLET HIT =================
        for b in bullets[:]:
            for a in asteroids[:]:
                if b.rect.colliderect(a.rect):
                    bullets.remove(b)
                    asteroids.remove(a)
                    score += 50
                    break

            if boss_active and boss and b.rect.colliderect(boss.rect):
                boss.hp -= 10
                bullets.remove(b)

        # ================= DRAW =================
        player.draw()

        for b in bullets:
            b.draw()

        for a in asteroids:
            a.draw()

        screen.blit(font.render(f"Level: {level}", True, (255,255,255)), (50, 50))
        screen.blit(font.render(f"Lives: {player.lives}", True, (255,100,100)), (50, 110))

    elif state == GAME_OVER:
        game_over_text.draw(screen, (255,80,80))

        restart_rect = restart_img.get_rect(center=(WIDTH//2-150, HEIGHT//2))
        exit_rect = exit_img.get_rect(center=(WIDTH//2+150, HEIGHT//2))

        screen.blit(restart_img, restart_rect)
        screen.blit(exit_img, exit_rect)

        if click:
            if restart_rect.collidepoint(mx, my):
                game_over_text.start_delete()
                state = PLAYING
                reset()
            if exit_rect.collidepoint(mx, my):
                sys.exit()

    pygame.display.update()