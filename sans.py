import pygame
import random
import math
from constants import WHITE, BLACK, BLUE, YELLOW, JACKET_BLUE
from utils import get_font


SANS_DIALOGUES_INTRO = [
    "heh heh heh...",
    "wiesz, jestes dosc uparty...\nwiele osob juz by sie poddalo.",
    "ale ty nie. tylko idziesz... i idziesz...",
    "w koncu tu dotarles. tylko nas dwoje.",
    "gotowy? szkoda.",
]

SANS_ATTACK_TAUNTS = [
    "co, myslales ze bedzie latwo?",
    "hej, chcesz uslyszec zart?",
    "...zartuje, nawet nie zaczalem.",
    "geeeeeet dunked on!",
    "uwaga! leci atak!",
    "no dobra, skoncz ten taniec.",
    "to tylko rozgrzewka, maly.",
    "wiesz, ja tez sie mecze.",
    "nie patrz tak na mnie.",
    "heh, nadal stoisz?",
    "do you wanna have a bad time?",
    "probujesz zyskac LV? tutaj?",
    "moj brat bardzo cie lubil, wiesz?",
    "zastanawiam sie co bylo w twoim sercu.",
]

SANS_ACT_CHECK = "* SANS - ATK 1 DEF 1\n* Najlatwiejszy przeciwnik.\n* Mozesz spokojnie wygrac."

SANS_MERCY_REFUSE = [
    "* sans nie wyglada na zainteresowanego.",
    "* sans udaje ze spi. zaczyna chrapac bardzo glosno.",
    "* sans mowi: nie dziekuje.",
    "* moze w innej osi czasu.",
    "* sans tylko patrzy.",
]

SANS_FIGHT_DODGE = [
    "* chybiles. smutne.",
    "* sans mowi: not bad.",
    "* sans mowi: what? myslales ze dam sie trafic?",
    "* moze sprobuj troche wolniej.",
    "* sans: heh. nawet nie musialem sie ruszyc.",
]

SANS_SPARE_FINAL = [
    "heh...",
    "heh heh heh...",
    "wiesz co? ja nawet juz nie wiem po co to robie.",
    "powinienem wziac urlop.",
    "ktos mi mowil, ze czlowiek moze sie zmienic.",
    "ze nawet najgorszy...",
    "moze byc dobry. jesli sprobuje.",
    "a ty... probujesz?",
    "heh. jestem wykonczony.",
    "moze po prostu...",
    "zdrzemnac sie chwile...",
]


class Sans:
    def __init__(self):
        self.x = 400
        self.y = 150
        self.hp = 1
        self.max_hp = 1
        self.asleep = False
        self.dead = False
        self.float_timer = 0
        self.blink_timer = 0
        self.blink_state = 0
        self.eye_glow = False
        self.eye_glow_timer = 0
        self.shake = 0

    def update(self):
        self.float_timer += 1
        self.blink_timer += 1
        if self.blink_timer > 100 and self.blink_state == 0:
            self.blink_state = 1
            self.blink_timer = 0
        elif self.blink_timer > 6 and self.blink_state == 1:
            self.blink_state = 0
            self.blink_timer = 0
        if self.shake > 0:
            self.shake -= 1
        if self.eye_glow:
            self.eye_glow_timer -= 1
            if self.eye_glow_timer <= 0:
                self.eye_glow = False

    def trigger_eye_glow(self):
        self.eye_glow = True
        self.eye_glow_timer = 120

    def draw(self, surface):
        ox = random.randint(-2, 2) if self.shake > 0 else 0
        oy = random.randint(-2, 2) if self.shake > 0 else 0
        bob = math.sin(self.float_timer * 0.05) * 3
        cx = int(self.x + ox)
        cy = int(self.y + oy + bob)

        if self.asleep:
            self._draw_sleeping(surface, cx, cy)
            return

        head_r = 30
        pygame.draw.ellipse(surface, WHITE, (cx - head_r, cy - head_r, head_r * 2, head_r * 2))
        pygame.draw.ellipse(surface, BLACK, (cx - head_r, cy - head_r, head_r * 2, head_r * 2), 2)

        if self.blink_state == 1:
            pygame.draw.line(surface, BLACK, (cx - 16, cy - 5), (cx - 6, cy - 5), 3)
            pygame.draw.line(surface, BLACK, (cx + 6, cy - 5), (cx + 16, cy - 5), 3)
        else:
            pygame.draw.ellipse(surface, BLACK, (cx - 18, cy - 12, 12, 14))
            pygame.draw.ellipse(surface, BLACK, (cx + 6, cy - 12, 12, 14))
            if self.eye_glow:
                pygame.draw.circle(surface, BLUE, (cx - 12, cy - 5), 6)
                pygame.draw.circle(surface, YELLOW, (cx - 12, cy - 5), 3)
            else:
                pygame.draw.circle(surface, WHITE, (cx - 12, cy - 5), 3)
                pygame.draw.circle(surface, WHITE, (cx + 12, cy - 5), 3)

        pygame.draw.arc(surface, BLACK, (cx - 15, cy, 30, 15), math.pi, 2 * math.pi, 3)

        jacket_rect = pygame.Rect(cx - 40, cy + 25, 80, 50)
        pygame.draw.rect(surface, JACKET_BLUE, jacket_rect)
        pygame.draw.rect(surface, BLACK, jacket_rect, 2)
        pygame.draw.rect(surface, WHITE, (cx - 8, cy + 25, 16, 50))
        pygame.draw.polygon(surface, JACKET_BLUE, [
            (cx - 40, cy + 30),
            (cx - 52, cy + 15),
            (cx - 35, cy + 8),
        ])
        pygame.draw.polygon(surface, JACKET_BLUE, [
            (cx + 40, cy + 30),
            (cx + 52, cy + 15),
            (cx + 35, cy + 8),
        ])
        pygame.draw.rect(surface, (40, 40, 40), (cx - 30, cy + 72, 60, 18))

    def _draw_sleeping(self, surface, cx, cy):
        head_r = 30
        pygame.draw.ellipse(surface, WHITE, (cx - head_r, cy - head_r, head_r * 2, head_r * 2))
        pygame.draw.ellipse(surface, BLACK, (cx - head_r, cy - head_r, head_r * 2, head_r * 2), 2)
        pygame.draw.arc(surface, BLACK, (cx - 18, cy - 10, 14, 12), 0, math.pi, 3)
        pygame.draw.arc(surface, BLACK, (cx + 4, cy - 10, 14, 12), 0, math.pi, 3)
        pygame.draw.arc(surface, BLACK, (cx - 10, cy + 3, 20, 10), math.pi, 2 * math.pi, 2)
        jacket_rect = pygame.Rect(cx - 40, cy + 25, 80, 50)
        pygame.draw.rect(surface, JACKET_BLUE, jacket_rect)
        pygame.draw.rect(surface, BLACK, jacket_rect, 2)
        pygame.draw.rect(surface, WHITE, (cx - 8, cy + 25, 16, 50))
        pygame.draw.rect(surface, (40, 40, 40), (cx - 30, cy + 72, 60, 18))
        font = get_font(22)
        surface.blit(font.render("Z", True, WHITE), (cx + 30, cy - 45))
        surface.blit(font.render("z", True, WHITE), (cx + 42, cy - 30))
        surface.blit(font.render("z", True, WHITE), (cx + 52, cy - 15))
