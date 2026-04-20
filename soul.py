import pygame
from constants import (
    SOUL_SIZE, SOUL_SPEED, MAX_HP, INVULN_TIME,
    RED, BLUE,
)


class Soul:
    def __init__(self, x, y):
        self.x = float(x)
        self.y = float(y)
        self.size = SOUL_SIZE
        self.speed = SOUL_SPEED
        self.mode = "red"
        self.vy = 0.0
        self.gravity = 0.55
        self.jump_power = -8.5
        self.on_ground = False
        self.gravity_dir = 1
        self.invuln = 0
        self.hp = MAX_HP
        self.max_hp = MAX_HP
        self.kr = 0.0
        self.prev_x = self.x
        self.prev_y = self.y
        self._jump_held = False

    def set_mode(self, mode):
        if self.mode != mode:
            self.mode = mode
            self.vy = 0.0
            self.on_ground = False
            self.gravity_dir = 1

    def heal(self, amount):
        self.hp = min(self.max_hp, self.hp + amount)
        self.kr = 0.0

    def update(self, keys, battle_box):
        self.prev_x = self.x
        self.prev_y = self.y

        if self.invuln > 0:
            self.invuln -= 1

        if self.kr > 0:
            self.hp -= 0.08
            self.kr -= 0.08
            if self.hp < 1:
                self.hp = 1
            if self.kr < 0:
                self.kr = 0

        if self.mode == "red":
            dx, dy = 0.0, 0.0
            if keys[pygame.K_LEFT] or keys[pygame.K_a]:
                dx -= self.speed
            if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
                dx += self.speed
            if keys[pygame.K_UP] or keys[pygame.K_w]:
                dy -= self.speed
            if keys[pygame.K_DOWN] or keys[pygame.K_s]:
                dy += self.speed
            self.x += dx
            self.y += dy
        else:  # blue mode - gravity
            dx = 0.0
            if keys[pygame.K_LEFT] or keys[pygame.K_a]:
                dx -= self.speed
            if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
                dx += self.speed
            self.x += dx
            self.vy += self.gravity * self.gravity_dir
            self.vy = max(-12, min(12, self.vy))
            self.y += self.vy
            jump_key = (
                keys[pygame.K_UP] or keys[pygame.K_w]
                or keys[pygame.K_SPACE] or keys[pygame.K_z]
            )
            if jump_key and self.on_ground and not self._jump_held:
                self.vy = self.jump_power * self.gravity_dir
                self.on_ground = False
                self._jump_held = True
            if not jump_key:
                self._jump_held = False

        half = self.size / 2
        if self.x < battle_box.left + half:
            self.x = battle_box.left + half
        if self.x > battle_box.right - half:
            self.x = battle_box.right - half
        if self.y < battle_box.top + half:
            self.y = battle_box.top + half
            if self.mode == "blue":
                if self.gravity_dir == -1:
                    self.on_ground = True
                    self.vy = 0
                else:
                    self.vy = max(self.vy, 0)
        if self.y > battle_box.bottom - half:
            self.y = battle_box.bottom - half
            if self.mode == "blue":
                if self.gravity_dir == 1:
                    self.on_ground = True
                    self.vy = 0
                else:
                    self.vy = min(self.vy, 0)

    def is_moving(self):
        return abs(self.x - self.prev_x) > 0.3 or abs(self.y - self.prev_y) > 0.3

    def draw(self, surface):
        if self.invuln > 0 and (self.invuln // 3) % 2 == 0:
            return
        color = RED if self.mode == "red" else BLUE
        s = self.size
        cx, cy = int(self.x), int(self.y)
        pygame.draw.circle(surface, color, (cx - s // 4, cy - s // 5), s // 3 + 1)
        pygame.draw.circle(surface, color, (cx + s // 4, cy - s // 5), s // 3 + 1)
        points = [
            (cx - s // 2 - 1, cy),
            (cx + s // 2 + 1, cy),
            (cx, cy + s // 2 + 1),
        ]
        pygame.draw.polygon(surface, color, points)

    def get_rect(self):
        s = max(4, self.size // 2 - 1)
        return pygame.Rect(int(self.x - s / 2), int(self.y - s / 2), s, s)

    def take_damage(self, dmg):
        if self.invuln > 0:
            return False
        self.hp -= dmg
        self.invuln = INVULN_TIME
        self.kr += dmg * 0.4
        if self.hp < 0:
            self.hp = 0
        return True
