import pygame
import random
import math
from constants import WHITE, BLUE, LIGHT_BLUE, BLACK, LIGHT_GRAY


class Bone:
    def __init__(self, x, y, width, height, vx=0, vy=0, color=WHITE, damage=3):
        self.x = float(x)
        self.y = float(y)
        self.width = width
        self.height = height
        self.vx = vx
        self.vy = vy
        self.color = color
        self.damage = damage
        self.dead = False
        self.life = 600

    def update(self):
        self.x += self.vx
        self.y += self.vy
        self.life -= 1
        if self.life <= 0:
            self.dead = True

    def draw(self, surface):
        rect = pygame.Rect(int(self.x), int(self.y), self.width, self.height)
        pygame.draw.rect(surface, self.color, rect)
        if self.height > self.width:
            cap = self.width // 2 + 2
            pygame.draw.circle(
                surface, self.color,
                (int(self.x + self.width / 2), int(self.y)), cap,
            )
            pygame.draw.circle(
                surface, self.color,
                (int(self.x + self.width / 2), int(self.y + self.height)), cap,
            )
        else:
            cap = self.height // 2 + 2
            pygame.draw.circle(
                surface, self.color,
                (int(self.x), int(self.y + self.height / 2)), cap,
            )
            pygame.draw.circle(
                surface, self.color,
                (int(self.x + self.width), int(self.y + self.height / 2)), cap,
            )

    def get_rect(self):
        return pygame.Rect(int(self.x), int(self.y), self.width, self.height)

    def check_collision(self, soul):
        if not self.get_rect().colliderect(soul.get_rect()):
            return False
        if self.color == BLUE and not soul.is_moving():
            return False
        return True

    def is_offscreen(self, box):
        if self.x + self.width < box.left - 100:
            return True
        if self.x > box.right + 100:
            return True
        if self.y + self.height < box.top - 100:
            return True
        if self.y > box.bottom + 100:
            return True
        return False


class GasterBlaster:
    def __init__(self, x, y, target_x, target_y, warn_time=28, fire_time=22, width=36):
        self.angle = math.atan2(target_y - y, target_x - x)
        self.target_x = x
        self.target_y = y
        self.start_x = x + math.cos(self.angle + math.pi) * 90
        self.start_y = y + math.sin(self.angle + math.pi) * 90
        self.x = self.start_x
        self.y = self.start_y
        self.warn_timer = warn_time
        self.fire_timer = fire_time
        self.state = "approach"
        self.approach_timer = 12
        self.leave_timer = 12
        self.dead = False
        self.damage = 4
        self.laser_width = width
        self.scale = 0.2

    def update(self):
        if self.state == "approach":
            self.approach_timer -= 1
            t = 1.0 - max(0, self.approach_timer) / 12
            self.x = self.start_x + (self.target_x - self.start_x) * t
            self.y = self.start_y + (self.target_y - self.start_y) * t
            self.scale = 0.2 + 0.8 * t
            if self.approach_timer <= 0:
                self.state = "warning"
        elif self.state == "warning":
            self.warn_timer -= 1
            if self.warn_timer <= 0:
                self.state = "firing"
        elif self.state == "firing":
            self.fire_timer -= 1
            if self.fire_timer <= 0:
                self.state = "leaving"
        elif self.state == "leaving":
            self.leave_timer -= 1
            self.x += math.cos(self.angle + math.pi) * 6
            self.y += math.sin(self.angle + math.pi) * 6
            self.scale = max(0, self.scale - 0.08)
            if self.leave_timer <= 0:
                self.dead = True

    def draw(self, surface):
        if self.scale <= 0:
            return
        size = max(4, int(30 * self.scale))
        sx, sy = int(self.x), int(self.y)
        pygame.draw.circle(surface, WHITE, (sx, sy), size)
        pygame.draw.circle(surface, LIGHT_GRAY, (sx, sy), size, 2)
        if size > 6:
            ey = max(2, size // 4)
            pygame.draw.circle(surface, BLACK, (sx - size // 3, sy - size // 5), ey)
            pygame.draw.circle(surface, BLACK, (sx + size // 3, sy - size // 5), ey)
            pygame.draw.line(
                surface, BLACK,
                (sx - size // 3, sy + size // 3),
                (sx + size // 3, sy + size // 3),
                max(2, size // 8),
            )

        if self.state == "warning":
            self._draw_laser(surface, 2, LIGHT_BLUE)
        elif self.state == "firing":
            self._draw_laser(surface, self.laser_width, LIGHT_BLUE)
            self._draw_laser(surface, max(1, self.laser_width - 12), WHITE)

    def _draw_laser(self, surface, width, color):
        length = 1400
        end_x = self.x + math.cos(self.angle) * length
        end_y = self.y + math.sin(self.angle) * length
        if width > 0:
            pygame.draw.line(surface, color, (self.x, self.y), (end_x, end_y), width)

    def check_collision(self, soul):
        if self.state != "firing":
            return False
        vx = soul.x - self.x
        vy = soul.y - self.y
        dx = math.cos(self.angle)
        dy = math.sin(self.angle)
        perp = abs(vx * dy - vy * dx)
        along = vx * dx + vy * dy
        return perp < self.laser_width / 2 - 3 and along > 0

    def is_offscreen(self, box):
        return self.dead


class Attack:
    def __init__(self, battle_box):
        self.battle_box = battle_box
        self.done = False
        self.projectiles = []
        self.timer = 0
        self.duration = 300
        self.soul_mode = "red"
        self.name = "Atak"

    def start(self, soul):
        self.timer = 0
        self.projectiles = []
        self.done = False
        soul.set_mode(self.soul_mode)
        soul.x = self.battle_box.centerx
        soul.y = self.battle_box.centery
        soul.vy = 0

    def update(self, soul):
        self.timer += 1
        self._spawn(soul)
        for p in self.projectiles[:]:
            p.update()
            if p.dead or p.is_offscreen(self.battle_box):
                if p in self.projectiles:
                    self.projectiles.remove(p)
                continue
            if p.check_collision(soul):
                soul.take_damage(p.damage)
        if self.timer >= self.duration and not self.projectiles:
            self.done = True

    def _spawn(self, soul):
        pass

    def draw(self, surface):
        for p in self.projectiles:
            p.draw(surface)


class BoneRainAttack(Attack):
    def __init__(self, battle_box):
        super().__init__(battle_box)
        self.duration = 280
        self.name = "Deszcz kosci"
        self.spawn_timer = 0

    def _spawn(self, soul):
        if self.timer > self.duration - 60:
            return
        self.spawn_timer -= 1
        if self.spawn_timer <= 0:
            self.spawn_timer = random.randint(10, 22)
            height = random.randint(30, 70)
            x = random.randint(self.battle_box.left + 5, self.battle_box.right - 18)
            self.projectiles.append(Bone(x, self.battle_box.bottom, 12, height, vy=-2.8))
            if random.random() < 0.4:
                h2 = random.randint(25, 55)
                x2 = random.randint(self.battle_box.left + 5, self.battle_box.right - 18)
                self.projectiles.append(
                    Bone(x2, self.battle_box.top - h2, 12, h2, vy=2.4)
                )


class BoneSweepAttack(Attack):
    def __init__(self, battle_box):
        super().__init__(battle_box)
        self.duration = 360
        self.name = "Sciana kosci"
        self.spawn_timer = 40

    def _spawn(self, soul):
        if self.timer > self.duration - 120:
            return
        self.spawn_timer -= 1
        if self.spawn_timer <= 0:
            self.spawn_timer = random.randint(55, 85)
            from_left = random.choice([True, False])
            gap_y = random.randint(
                self.battle_box.top + 25,
                self.battle_box.bottom - 60,
            )
            gap_size = 55
            upper_h = gap_y - self.battle_box.top
            lower_h = self.battle_box.bottom - (gap_y + gap_size)
            vx = -3.5 if not from_left else 3.5
            x = self.battle_box.right + 5 if not from_left else self.battle_box.left - 17
            if upper_h > 10:
                self.projectiles.append(
                    Bone(x, self.battle_box.top, 12, upper_h, vx=vx)
                )
            if lower_h > 10:
                self.projectiles.append(
                    Bone(x, gap_y + gap_size, 12, lower_h, vx=vx)
                )


class BlueBoneAttack(Attack):
    def __init__(self, battle_box):
        super().__init__(battle_box)
        self.duration = 360
        self.name = "Niebieskie kosci"
        self.spawn_timer = 20

    def _spawn(self, soul):
        if self.timer > self.duration - 80:
            return
        self.spawn_timer -= 1
        if self.spawn_timer <= 0:
            self.spawn_timer = random.randint(30, 55)
            side = random.choice(["left", "right"])
            y = random.randint(
                self.battle_box.top + 10,
                self.battle_box.bottom - 20,
            )
            color_choice = BLUE if random.random() < 0.7 else WHITE
            if side == "left":
                self.projectiles.append(
                    Bone(self.battle_box.left - 80, y, 80, 10, vx=4, color=color_choice, damage=4)
                )
            else:
                self.projectiles.append(
                    Bone(self.battle_box.right, y, 80, 10, vx=-4, color=color_choice, damage=4)
                )


class GasterBlasterAttack(Attack):
    def __init__(self, battle_box):
        super().__init__(battle_box)
        self.duration = 360
        self.name = "Gaster Blaster"
        self.spawn_timer = 25
        self.shots = 0
        self.max_shots = 5

    def _spawn(self, soul):
        if self.shots >= self.max_shots:
            return
        self.spawn_timer -= 1
        if self.spawn_timer <= 0:
            self.spawn_timer = 55
            self.shots += 1
            box = self.battle_box
            side = random.choice(["top", "bottom", "left", "right"])
            if side == "top":
                x = random.randint(box.left, box.right)
                y = box.top - 80
                tx = x + random.randint(-80, 80)
                ty = box.bottom + 80
            elif side == "bottom":
                x = random.randint(box.left, box.right)
                y = box.bottom + 80
                tx = x + random.randint(-80, 80)
                ty = box.top - 80
            elif side == "left":
                x = box.left - 80
                y = random.randint(box.top, box.bottom)
                tx = box.right + 80
                ty = y + random.randint(-60, 60)
            else:
                x = box.right + 80
                y = random.randint(box.top, box.bottom)
                tx = box.left - 80
                ty = y + random.randint(-60, 60)
            self.projectiles.append(
                GasterBlaster(x, y, tx, ty, warn_time=26, fire_time=18)
            )


class PlatformAttack(Attack):
    def __init__(self, battle_box):
        super().__init__(battle_box)
        self.duration = 360
        self.name = "Platformy (Blue Soul)"
        self.soul_mode = "blue"
        self.spawn_timer = 40

    def start(self, soul):
        super().start(soul)
        soul.x = self.battle_box.left + 30
        soul.y = self.battle_box.bottom - 30

    def _spawn(self, soul):
        if self.timer > self.duration - 80:
            return
        self.spawn_timer -= 1
        if self.spawn_timer <= 0:
            self.spawn_timer = random.randint(45, 75)
            height = random.randint(30, 85)
            self.projectiles.append(
                Bone(
                    self.battle_box.right, self.battle_box.bottom - height,
                    14, height, vx=-3.8, damage=3,
                )
            )
            if random.random() < 0.35:
                h2 = random.randint(20, 45)
                self.projectiles.append(
                    Bone(
                        self.battle_box.right, self.battle_box.top,
                        14, h2, vx=-3.8, damage=3,
                    )
                )


class MixedAttack(Attack):
    def __init__(self, battle_box):
        super().__init__(battle_box)
        self.duration = 420
        self.name = "Chaos"
        self.spawn_bone_timer = 0
        self.spawn_blaster_timer = 70

    def _spawn(self, soul):
        if self.timer > self.duration - 120:
            return
        self.spawn_bone_timer -= 1
        self.spawn_blaster_timer -= 1
        if self.spawn_bone_timer <= 0:
            self.spawn_bone_timer = random.randint(22, 42)
            height = random.randint(20, 55)
            x = random.randint(self.battle_box.left + 5, self.battle_box.right - 18)
            from_top = random.random() < 0.5
            if from_top:
                self.projectiles.append(
                    Bone(x, self.battle_box.top - height, 11, height, vy=2.8)
                )
            else:
                self.projectiles.append(
                    Bone(x, self.battle_box.bottom, 11, height, vy=-2.8)
                )
        if self.spawn_blaster_timer <= 0:
            self.spawn_blaster_timer = 110
            box = self.battle_box
            side = random.choice(["left", "right"])
            y = random.randint(box.top + 10, box.bottom - 10)
            if side == "left":
                self.projectiles.append(
                    GasterBlaster(
                        box.left - 80, y, box.right + 80, y,
                        warn_time=32, fire_time=16, width=30,
                    )
                )
            else:
                self.projectiles.append(
                    GasterBlaster(
                        box.right + 80, y, box.left - 80, y,
                        warn_time=32, fire_time=16, width=30,
                    )
                )
