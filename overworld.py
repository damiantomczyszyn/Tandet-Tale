import pygame
import math
import random as _rand
from constants import (
    SCREEN_WIDTH, SCREEN_HEIGHT, BLACK, WHITE, YELLOW, LIGHT_GRAY,
    DARK_GRAY, SKIN,
)
from utils import draw_text, draw_text_wrapped, TypeWriter

TILE_SIZE = 32


class NPC:
    def __init__(self, x, y, color, name, dialogues, triggers_battle=False):
        self.x = x
        self.y = y
        self.color = color
        self.name = name
        self.dialogues = dialogues
        self.width = 28
        self.height = 36
        self.triggers_battle = triggers_battle

    def draw(self, surface):
        if self.name.lower() == "papyrus":
            self._draw_papyrus(surface)
        elif self.name.lower() == "sans":
            self._draw_sans_sprite(surface)
        elif self.name.lower() in ("pies", "dog"):
            self._draw_dog(surface)
        else:
            pygame.draw.rect(surface, self.color, (self.x, self.y, self.width, self.height))
            pygame.draw.rect(surface, BLACK, (self.x, self.y, self.width, self.height), 1)

    def _draw_papyrus(self, surface):
        pygame.draw.rect(surface, (200, 200, 200), (self.x + 6, self.y + 12, 16, 18))  # armor body
        pygame.draw.rect(surface, (150, 50, 200), (self.x + 8, self.y + 14, 12, 6))  # chest
        pygame.draw.ellipse(surface, WHITE, (self.x + 4, self.y - 2, 20, 18))
        pygame.draw.ellipse(surface, BLACK, (self.x + 8, self.y + 3, 3, 4))
        pygame.draw.ellipse(surface, BLACK, (self.x + 17, self.y + 3, 3, 4))
        pygame.draw.arc(surface, BLACK, (self.x + 8, self.y + 9, 12, 6), math.pi, 2 * math.pi, 2)
        pygame.draw.polygon(surface, (180, 30, 30), [
            (self.x + 4, self.y + 12),
            (self.x - 3, self.y + 30),
            (self.x + 12, self.y + 25),
        ])
        pygame.draw.rect(surface, (100, 80, 50), (self.x + 10, self.y + 30, 8, 6))

    def _draw_sans_sprite(self, surface):
        pygame.draw.ellipse(surface, WHITE, (self.x + 3, self.y - 2, 22, 18))
        pygame.draw.ellipse(surface, BLACK, (self.x + 7, self.y + 3, 4, 5))
        pygame.draw.ellipse(surface, BLACK, (self.x + 17, self.y + 3, 4, 5))
        pygame.draw.circle(surface, WHITE, (self.x + 9, self.y + 5), 1)
        pygame.draw.circle(surface, WHITE, (self.x + 19, self.y + 5), 1)
        pygame.draw.arc(surface, BLACK, (self.x + 8, self.y + 9, 12, 4), math.pi, 2 * math.pi, 2)
        pygame.draw.rect(surface, (50, 100, 180), (self.x + 4, self.y + 15, 20, 15))
        pygame.draw.rect(surface, WHITE, (self.x + 12, self.y + 15, 4, 15))
        pygame.draw.rect(surface, (40, 40, 40), (self.x + 6, self.y + 30, 16, 6))

    def _draw_dog(self, surface):
        pygame.draw.ellipse(surface, self.color, (self.x, self.y + 10, 30, 20))
        pygame.draw.circle(surface, self.color, (self.x + 24, self.y + 12), 8)
        pygame.draw.circle(surface, BLACK, (self.x + 22, self.y + 10), 1)
        pygame.draw.circle(surface, BLACK, (self.x + 26, self.y + 10), 1)
        pygame.draw.line(surface, BLACK, (self.x + 3, self.y + 15), (self.x - 3, self.y + 10), 2)
        for lx in (5, 12, 19, 25):
            pygame.draw.line(
                surface, self.color,
                (self.x + lx, self.y + 28),
                (self.x + lx, self.y + 34), 3,
            )

    def get_rect(self):
        return pygame.Rect(self.x, self.y, self.width, self.height)


class SavePoint:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.width = TILE_SIZE
        self.height = TILE_SIZE
        self.bounce = 0.0

    def draw(self, surface):
        self.bounce += 0.12
        offset = int(math.sin(self.bounce) * 2)
        cx = self.x + 16
        cy = self.y + 16 + offset
        points = []
        for i in range(10):
            angle = -math.pi / 2 + i * (math.pi / 5)
            r = 14 if i % 2 == 0 else 6
            points.append((cx + math.cos(angle) * r, cy + math.sin(angle) * r))
        pygame.draw.polygon(surface, YELLOW, points)
        pygame.draw.polygon(surface, (255, 200, 0), points, 2)

    def get_rect(self):
        return pygame.Rect(self.x, self.y, self.width, self.height)


class Door:
    def __init__(self, x, y, target_map, target_x, target_y, width=TILE_SIZE, height=TILE_SIZE, label=""):
        self.x = x
        self.y = y
        self.target_map = target_map
        self.target_x = target_x
        self.target_y = target_y
        self.width = width
        self.height = height
        self.label = label

    def draw(self, surface):
        pygame.draw.rect(surface, (80, 50, 30), (self.x, self.y, self.width, self.height))
        pygame.draw.rect(surface, YELLOW, (self.x, self.y, self.width, self.height), 2)
        if self.label:
            draw_text(surface, self.label, self.x + self.width // 2, self.y - 15, 12, YELLOW, center=True)

    def get_rect(self):
        return pygame.Rect(self.x, self.y, self.width, self.height)


class Player:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.width = 22
        self.height = 30
        self.speed = 2.8
        self.facing = "down"
        self.anim_timer = 0
        self.step = 0

    def update(self, keys, obstacles):
        dx, dy = 0, 0
        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            dx -= self.speed
            self.facing = "left"
        if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            dx += self.speed
            self.facing = "right"
        if keys[pygame.K_UP] or keys[pygame.K_w]:
            dy -= self.speed
            self.facing = "up"
        if keys[pygame.K_DOWN] or keys[pygame.K_s]:
            dy += self.speed
            self.facing = "down"

        new_rect = pygame.Rect(int(self.x + dx), int(self.y), self.width, self.height)
        if not self._collides(new_rect, obstacles):
            self.x += dx
        new_rect = pygame.Rect(int(self.x), int(self.y + dy), self.width, self.height)
        if not self._collides(new_rect, obstacles):
            self.y += dy

        if dx != 0 or dy != 0:
            self.anim_timer += 1
            if self.anim_timer % 12 == 0:
                self.step = (self.step + 1) % 2

        self.x = max(0, min(self.x, SCREEN_WIDTH - self.width))
        self.y = max(0, min(self.y, SCREEN_HEIGHT - self.height))

    def _collides(self, rect, obstacles):
        for obs in obstacles:
            if rect.colliderect(obs):
                return True
        return False

    def draw(self, surface):
        x, y = int(self.x), int(self.y)
        pygame.draw.rect(surface, (140, 70, 110), (x + 2, y + 12, 18, 12))
        pygame.draw.rect(surface, (40, 50, 100), (x + 2, y + 22, 18, 6))
        leg_offset = 2 if self.step == 1 else 0
        pygame.draw.rect(surface, (40, 50, 100), (x + 4, y + 26, 5, 4 + leg_offset))
        pygame.draw.rect(surface, (40, 50, 100), (x + 13, y + 26, 5, 4 + (2 - leg_offset)))
        pygame.draw.ellipse(surface, SKIN, (x + 3, y, 16, 14))
        pygame.draw.rect(surface, (80, 55, 30), (x + 2, y - 1, 18, 5))
        if self.facing == "down":
            pygame.draw.line(surface, BLACK, (x + 7, y + 6), (x + 8, y + 6), 2)
            pygame.draw.line(surface, BLACK, (x + 14, y + 6), (x + 15, y + 6), 2)
        elif self.facing == "left":
            pygame.draw.line(surface, BLACK, (x + 5, y + 6), (x + 7, y + 6), 2)
        elif self.facing == "right":
            pygame.draw.line(surface, BLACK, (x + 15, y + 6), (x + 17, y + 6), 2)

    def get_rect(self):
        return pygame.Rect(int(self.x), int(self.y), self.width, self.height)

    def get_front_rect(self):
        rect = self.get_rect()
        if self.facing == "down":
            rect.y += self.height - 4
        elif self.facing == "up":
            rect.y -= self.height - 4
        elif self.facing == "left":
            rect.x -= self.width - 4
        elif self.facing == "right":
            rect.x += self.width - 4
        return rect


class Map:
    def __init__(self, name, bg_color):
        self.name = name
        self.bg_color = bg_color
        self.walls = []
        self.npcs = []
        self.save_points = []
        self.doors = []
        self.decorations = []

    def get_obstacles(self):
        obstacles = list(self.walls)
        for n in self.npcs:
            obstacles.append(n.get_rect())
        return obstacles

    def draw(self, surface):
        surface.fill(self.bg_color)
        for dec in self.decorations:
            dec(surface)
        for w in self.walls:
            pygame.draw.rect(surface, DARK_GRAY, w)
            pygame.draw.rect(surface, BLACK, w, 1)
        for d in self.doors:
            d.draw(surface)
        for sp in self.save_points:
            sp.draw(surface)
        for n in self.npcs:
            n.draw(surface)


def _snowdin_decor(surface):
    r = _rand.Random(42)
    for _ in range(80):
        x = r.randint(0, SCREEN_WIDTH)
        y = r.randint(40, SCREEN_HEIGHT - 40)
        pygame.draw.circle(surface, WHITE, (x, y), r.choice([1, 2]))
    for i in range(4):
        x = 100 + i * 160
        pygame.draw.polygon(surface, (20, 80, 30), [
            (x, 320), (x + 45, 220), (x + 90, 320),
        ])
        pygame.draw.polygon(surface, (10, 60, 20), [
            (x + 15, 280), (x + 45, 200), (x + 75, 280),
        ])
        pygame.draw.rect(surface, (80, 50, 20), (x + 40, 320, 12, 20))


def _hall_decor(surface):
    for i in range(6):
        x = 80 + i * 120
        pygame.draw.rect(surface, (120, 100, 60), (x, 110, 30, 380))
        pygame.draw.rect(surface, YELLOW, (x - 5, 110, 40, 15))
        pygame.draw.rect(surface, YELLOW, (x - 5, 475, 40, 15))
    for i in range(5):
        x = 140 + i * 120
        pygame.draw.rect(surface, (255, 200, 100), (x, 40, 60, 55))
        pygame.draw.line(surface, BLACK, (x + 30, 40), (x + 30, 95), 2)
        pygame.draw.line(surface, BLACK, (x, 67), (x + 60, 67), 2)
    pygame.draw.rect(surface, (100, 80, 40), (0, 495, SCREEN_WIDTH, 20))


def make_snowdin():
    m = Map("Snowdin", (220, 230, 240))
    m.decorations.append(_snowdin_decor)
    for i in range(6):
        m.walls.append(pygame.Rect(0, 40 + i * 80, 40, 70))
        m.walls.append(pygame.Rect(SCREEN_WIDTH - 40, 40 + i * 80, 40, 70))
    m.walls.append(pygame.Rect(0, 0, SCREEN_WIDTH, 40))
    m.walls.append(pygame.Rect(0, SCREEN_HEIGHT - 40, SCREEN_WIDTH, 40))
    m.walls.append(pygame.Rect(300, 400, 150, 40))  # snow mound
    m.npcs.append(NPC(220, 180, (255, 150, 50), "Papyrus", [
        "PAPYRUS: CZLOWIEKU! WITAJ W SNOWDIN!",
        "PAPYRUS: NYEH HEH HEH!",
        "PAPYRUS: UWAZAJ NA MOJEGO LENIWEGO BRATA SANSA!",
        "PAPYRUS: JEST W SALI SADOW NA KONCU.",
        "PAPYRUS: ALE JESTEM PEWIEN, ZE SIE ZAPRZYJAZNICIE!",
    ]))
    m.npcs.append(NPC(500, 300, (220, 220, 150), "Pies", [
        "* Maly bialy pies.",
        "PIES: woof!",
        "* Pies merdaniem ogonem prosi o pieszczote.",
        "* ...",
        "* Pies wydaje sie zadowolony.",
    ]))
    m.npcs.append(NPC(140, 430, (200, 150, 180), "Sklepikarz", [
        "* Liska za lada.",
        "SKLEPIKARZ: witaj w Snowdin.",
        "SKLEPIKARZ: uwazaj na siebie tam dalej.",
        "SKLEPIKARZ: slyszalam dziwne odglosy z Sali Sadow...",
    ]))
    m.save_points.append(SavePoint(400, 150))
    m.doors.append(Door(SCREEN_WIDTH - 42, 260, "judgment_hall", 60, 300, width=42, height=80, label="Sala Sadow"))
    return m


def make_judgment_hall():
    m = Map("Sala Sadow", (60, 45, 90))
    m.decorations.append(_hall_decor)
    m.walls.append(pygame.Rect(0, 0, SCREEN_WIDTH, 95))
    m.walls.append(pygame.Rect(0, SCREEN_HEIGHT - 95, SCREEN_WIDTH, 95))
    sans_npc = NPC(700, 280, (255, 255, 255), "Sans", [
        "sans: heya.",
        "sans: niezly dzien, prawda?",
        "sans: ptaki spiewaja, kwiaty kwitna...",
        "sans: w takie dni, dzieciaki jak ty...",
        "sans: ...powinny plonac w piekle.",
        "sans: gotowy? zacznijmy.",
    ], triggers_battle=True)
    m.npcs.append(sans_npc)
    m.save_points.append(SavePoint(130, 200))
    m.doors.append(Door(0, 260, "snowdin", SCREEN_WIDTH - 100, 300, width=30, height=80, label="Snowdin"))
    return m


class Overworld:
    def __init__(self, controller):
        self.controller = controller
        self.maps = {
            "snowdin": make_snowdin(),
            "judgment_hall": make_judgment_hall(),
        }
        self.current_map_name = "snowdin"
        self.player = Player(120, 300)
        self.state = "walking"
        self.dialogue_queue = []
        self.typewriter = None
        self.active_npc = None
        self.cooldown = 0

    @property
    def current_map(self):
        return self.maps[self.current_map_name]

    def handle_event(self, event):
        if event.type != pygame.KEYDOWN:
            return
        if self.state == "walking":
            if event.key in (pygame.K_z, pygame.K_RETURN, pygame.K_SPACE):
                self._try_interact()
        elif self.state == "dialogue":
            if event.key in (pygame.K_z, pygame.K_RETURN, pygame.K_SPACE):
                if not self.typewriter.done:
                    self.typewriter.skip()
                else:
                    self.dialogue_queue.pop(0)
                    if self.dialogue_queue:
                        self.typewriter.reset(self.dialogue_queue[0])
                    else:
                        if self.active_npc and self.active_npc.triggers_battle:
                            self.controller.start_battle()
                            return
                        self.state = "walking"
                        self.active_npc = None
        elif self.state == "save":
            if event.key in (pygame.K_z, pygame.K_RETURN, pygame.K_SPACE):
                if not self.typewriter.done:
                    self.typewriter.skip()
                else:
                    self.state = "walking"

    def _try_interact(self):
        front = self.player.get_front_rect()
        for npc in self.current_map.npcs:
            if front.colliderect(npc.get_rect()):
                self.dialogue_queue = list(npc.dialogues)
                self.typewriter = TypeWriter(self.dialogue_queue[0])
                self.state = "dialogue"
                self.active_npc = npc
                return
        for sp in self.current_map.save_points:
            if front.colliderect(sp.get_rect()):
                self.controller.save_heal()
                self.typewriter = TypeWriter(
                    "* ( Wspomnienie tego miejsca\n  napelnia cie Determinacja. )\n\n* HP w pelni odzyskane!"
                )
                self.state = "save"
                return

    def update(self, keys):
        if self.cooldown > 0:
            self.cooldown -= 1
        if self.state == "walking":
            obstacles = self.current_map.get_obstacles()
            self.player.update(keys, obstacles)
            if self.cooldown == 0:
                rect = self.player.get_rect()
                for door in self.current_map.doors:
                    if rect.colliderect(door.get_rect()):
                        self.current_map_name = door.target_map
                        self.player.x = door.target_x
                        self.player.y = door.target_y
                        self.cooldown = 20
                        break
        elif self.state in ("dialogue", "save"):
            self.typewriter.update()

    def draw(self, surface):
        self.current_map.draw(surface)
        self.player.draw(surface)
        draw_text(
            surface, f"[ {self.current_map.name} ]",
            SCREEN_WIDTH // 2, 10, 20, WHITE, center=True,
        )
        if self.state == "dialogue" or self.state == "save":
            self._draw_dialogue_box(surface, self.typewriter.get_display())
        else:
            draw_text(
                surface, "Z/SPACJA - akcja  |  WSAD/Strzalki - ruch",
                20, SCREEN_HEIGHT - 25, 13, LIGHT_GRAY,
            )

    def _draw_dialogue_box(self, surface, text):
        box_x = 40
        box_y = SCREEN_HEIGHT - 130
        box_w = SCREEN_WIDTH - 80
        box_h = 110
        pygame.draw.rect(surface, BLACK, (box_x, box_y, box_w, box_h))
        pygame.draw.rect(surface, WHITE, (box_x, box_y, box_w, box_h), 3)
        draw_text_wrapped(surface, text, box_x + 20, box_y + 20, box_w - 40, 17, WHITE)
