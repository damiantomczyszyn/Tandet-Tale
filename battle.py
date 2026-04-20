import pygame
import random
from constants import (
    SCREEN_WIDTH, SCREEN_HEIGHT, BLACK, WHITE, RED, DARK_RED, YELLOW,
    ORANGE, LIGHT_GRAY, BOX_BORDER,
)
from soul import Soul
from sans import (
    Sans, SANS_DIALOGUES_INTRO, SANS_ATTACK_TAUNTS, SANS_ACT_CHECK,
    SANS_MERCY_REFUSE, SANS_FIGHT_DODGE, SANS_SPARE_FINAL,
)
from attacks import (
    BoneRainAttack, BoneSweepAttack, BlueBoneAttack,
    GasterBlasterAttack, PlatformAttack, MixedAttack,
)
from utils import draw_text, draw_text_wrapped, TypeWriter


class BattleBox:
    def __init__(self, x, y, w, h):
        self.rect = pygame.Rect(x, y, w, h)

    def draw(self, surface):
        pygame.draw.rect(surface, BLACK, self.rect)
        pygame.draw.rect(surface, WHITE, self.rect, BOX_BORDER)

    @property
    def left(self):
        return self.rect.left

    @property
    def right(self):
        return self.rect.right

    @property
    def top(self):
        return self.rect.top

    @property
    def bottom(self):
        return self.rect.bottom

    @property
    def centerx(self):
        return self.rect.centerx

    @property
    def centery(self):
        return self.rect.centery

    @property
    def width(self):
        return self.rect.width

    @property
    def height(self):
        return self.rect.height


class Battle:
    PHASE_INTRO = "intro"
    PHASE_MENU = "menu"
    PHASE_FIGHT = "fight"
    PHASE_ACT = "act"
    PHASE_ITEM = "item"
    PHASE_MERCY = "mercy"
    PHASE_ATTACK = "attack"
    PHASE_RESULT = "result"
    PHASE_SLEEP = "sleep"
    PHASE_ENDING = "ending"
    PHASE_GAMEOVER = "gameover"

    def __init__(self, controller):
        self.controller = controller
        self.battle_box = BattleBox(250, 320, 300, 160)
        self.soul = Soul(self.battle_box.centerx, self.battle_box.centery)
        self.sans = Sans()

        self.menu_options = ["* WALCZ", "* DZIALAJ", "* PRZEDMIOT", "* LITOSC"]
        self.menu_index = 0
        self.submenu_index = 0

        self.phase = self.PHASE_INTRO
        self.intro_line = 0
        self.typewriter = TypeWriter(SANS_DIALOGUES_INTRO[0])

        self.attack_queue = [
            BoneRainAttack(self.battle_box),
            BoneSweepAttack(self.battle_box),
            BlueBoneAttack(self.battle_box),
            GasterBlasterAttack(self.battle_box),
            PlatformAttack(self.battle_box),
            MixedAttack(self.battle_box),
        ]
        self.current_attack = None
        self.attacks_done = 0
        self.max_attacks = 6

        self.items = [
            ("Monster Candy", 10),
            ("Spider Donut", 12),
            ("Sea Tea", 10),
            ("Cinnamon Bun", 22),
            ("Astro. Croissant", 21),
            ("Glamburger", 27),
            ("Legendary Hero", 40),
            ("Starfait", 14),
        ]

        self.turn = 0
        self.fight_bar_pos = 0.0
        self.fight_bar_dir = 1
        self.fight_bar_locked = False
        self.fight_lock_timer = 0
        self.fight_damage = 0
        self.player_fought = False
        self.player_spared = False
        self.sleep_line = 0

    def handle_event(self, event):
        if event.type != pygame.KEYDOWN:
            return
        key = event.key

        if self.phase == self.PHASE_INTRO:
            if key in (pygame.K_z, pygame.K_RETURN, pygame.K_SPACE):
                if not self.typewriter.done:
                    self.typewriter.skip()
                else:
                    self.intro_line += 1
                    if self.intro_line >= len(SANS_DIALOGUES_INTRO):
                        self._start_turn()
                    else:
                        self.typewriter.reset(SANS_DIALOGUES_INTRO[self.intro_line])

        elif self.phase == self.PHASE_MENU:
            if key in (pygame.K_LEFT, pygame.K_a):
                self.menu_index = (self.menu_index - 1) % 4
            elif key in (pygame.K_RIGHT, pygame.K_d):
                self.menu_index = (self.menu_index + 1) % 4
            elif key in (pygame.K_z, pygame.K_RETURN, pygame.K_SPACE):
                self._select_menu()

        elif self.phase == self.PHASE_FIGHT:
            if key in (pygame.K_z, pygame.K_RETURN, pygame.K_SPACE):
                if not self.fight_bar_locked:
                    self.fight_bar_locked = True
                    dist = abs(self.fight_bar_pos - 0.5) * 2
                    self.fight_damage = int(70 * (1 - dist))
                    self.fight_lock_timer = 25

        elif self.phase == self.PHASE_ACT:
            if key in (pygame.K_z, pygame.K_RETURN, pygame.K_SPACE):
                if not self.typewriter.done:
                    self.typewriter.skip()
                else:
                    self._end_turn_after_action()

        elif self.phase == self.PHASE_ITEM:
            if key in (pygame.K_UP, pygame.K_w):
                self.submenu_index = (self.submenu_index - 1) % max(1, len(self.items))
            elif key in (pygame.K_DOWN, pygame.K_s):
                self.submenu_index = (self.submenu_index + 1) % max(1, len(self.items))
            elif key in (pygame.K_z, pygame.K_RETURN, pygame.K_SPACE):
                if self.items:
                    name, heal = self.items.pop(self.submenu_index)
                    self.soul.heal(heal)
                    self.phase = self.PHASE_RESULT
                    self.typewriter = TypeWriter(
                        f"* Uzyles {name}.\n* Odzyskales {heal} HP!"
                    )
                    self.submenu_index = 0
            elif key == pygame.K_x:
                self.phase = self.PHASE_MENU

        elif self.phase == self.PHASE_MERCY:
            if key in (pygame.K_z, pygame.K_RETURN, pygame.K_SPACE):
                if not self.typewriter.done:
                    self.typewriter.skip()
                else:
                    if self.sans.asleep:
                        self.phase = self.PHASE_ENDING
                        self.player_spared = True
                        self.typewriter = TypeWriter(
                            "* OSZCZEDZILES SANSA.\n\n* Zostalo ci przebaczone.\n\n[NACISNIJ Z]"
                        )
                    else:
                        self._end_turn_after_action()

        elif self.phase == self.PHASE_RESULT:
            if key in (pygame.K_z, pygame.K_RETURN, pygame.K_SPACE):
                if not self.typewriter.done:
                    self.typewriter.skip()
                else:
                    if self.sans.dead:
                        self.phase = self.PHASE_ENDING
                        self.typewriter = TypeWriter(
                            "...\n\n...\n\ntak. to byl dobry atak.\n\n[NACISNIJ Z]"
                        )
                    else:
                        self._end_turn_after_action()

        elif self.phase == self.PHASE_SLEEP:
            if key in (pygame.K_z, pygame.K_RETURN, pygame.K_SPACE):
                if not self.typewriter.done:
                    self.typewriter.skip()
                else:
                    self.sleep_line += 1
                    if self.sleep_line >= len(SANS_SPARE_FINAL):
                        self.sans.asleep = True
                        self._start_turn()
                    else:
                        self.typewriter.reset(SANS_SPARE_FINAL[self.sleep_line])

        elif self.phase == self.PHASE_ENDING:
            if key in (pygame.K_z, pygame.K_RETURN, pygame.K_SPACE):
                if not self.typewriter.done:
                    self.typewriter.skip()
                else:
                    if self.player_fought and self.sans.dead:
                        self.controller.player_wins_genocide()
                    else:
                        self.controller.player_wins_pacifist()

        elif self.phase == self.PHASE_GAMEOVER:
            if key in (pygame.K_z, pygame.K_RETURN, pygame.K_SPACE):
                self.controller.player_lost()

    def _select_menu(self):
        if self.menu_index == 0:
            self.phase = self.PHASE_FIGHT
            self.fight_bar_pos = 0.0
            self.fight_bar_dir = 1
            self.fight_bar_locked = False
            self.fight_lock_timer = 0
            self.fight_damage = 0
        elif self.menu_index == 1:
            self.phase = self.PHASE_ACT
            self.typewriter = TypeWriter(SANS_ACT_CHECK)
        elif self.menu_index == 2:
            if self.items:
                self.phase = self.PHASE_ITEM
                self.submenu_index = 0
            else:
                self.phase = self.PHASE_RESULT
                self.typewriter = TypeWriter("* Nie masz zadnych przedmiotow!")
        elif self.menu_index == 3:
            self.phase = self.PHASE_MERCY
            if self.sans.asleep:
                self.typewriter = TypeWriter("* Oszczedzasz spiacego Sansa...")
            else:
                self.typewriter = TypeWriter(random.choice(SANS_MERCY_REFUSE))

    def _end_turn_after_action(self):
        self.turn += 1
        if self.attacks_done >= self.max_attacks:
            self._start_sleep_sequence()
        else:
            self._start_attack()

    def _start_turn(self):
        self.phase = self.PHASE_MENU
        self.menu_index = 0

    def _start_attack(self):
        self.phase = self.PHASE_ATTACK
        if self.attacks_done < len(self.attack_queue):
            self.current_attack = self.attack_queue[self.attacks_done]
        else:
            self.current_attack = MixedAttack(self.battle_box)
        self.current_attack.start(self.soul)
        self.sans.trigger_eye_glow()
        self.attacks_done += 1

    def _start_sleep_sequence(self):
        self.phase = self.PHASE_SLEEP
        self.sleep_line = 0
        self.typewriter = TypeWriter(SANS_SPARE_FINAL[0])

    def update(self, keys):
        self.sans.update()

        if self.phase == self.PHASE_INTRO:
            self.typewriter.update()

        elif self.phase == self.PHASE_FIGHT:
            if not self.fight_bar_locked:
                self.fight_bar_pos += self.fight_bar_dir * 0.022
                if self.fight_bar_pos >= 1:
                    self.fight_bar_pos = 1
                    self.fight_bar_dir = -1
                elif self.fight_bar_pos <= 0:
                    self.fight_bar_pos = 0
                    self.fight_bar_dir = 1
            else:
                self.fight_lock_timer -= 1
                if self.fight_lock_timer <= 0:
                    if self.sans.asleep:
                        self.sans.dead = True
                        self.player_fought = True
                        self.phase = self.PHASE_RESULT
                        self.typewriter = TypeWriter(
                            f"* * * K.O. * * *\n* Zabiles spiacego Sansa.\n* Czujesz... nic."
                        )
                    else:
                        self.sans.shake = 12
                        dodge = random.choice(SANS_FIGHT_DODGE)
                        self.phase = self.PHASE_RESULT
                        self.typewriter = TypeWriter(f"MISS!\n\n{dodge}")

        elif self.phase in (
            self.PHASE_ACT, self.PHASE_MERCY, self.PHASE_RESULT,
            self.PHASE_SLEEP, self.PHASE_ENDING,
        ):
            self.typewriter.update()

        elif self.phase == self.PHASE_ATTACK:
            self.soul.update(keys, self.battle_box)
            self.current_attack.update(self.soul)
            if self.soul.hp <= 0:
                self.phase = self.PHASE_GAMEOVER
                self.typewriter = TypeWriter(
                    "* ... czyzbys sie ... poddal?\n\n[NACISNIJ Z aby sprobowac od nowa]"
                )
            elif self.current_attack.done:
                self._start_turn()

        elif self.phase == self.PHASE_GAMEOVER:
            self.typewriter.update()

    def draw(self, surface):
        surface.fill(BLACK)

        if self.phase != self.PHASE_GAMEOVER:
            self.sans.draw(surface)
            self._draw_hud(surface)

        if self.phase == self.PHASE_INTRO:
            self._draw_dialogue_above(surface, self.typewriter.get_display())
        elif self.phase == self.PHASE_MENU:
            self._draw_dialogue_box_text(surface, "* Sans stoi ci na drodze.")
            self._draw_menu(surface)
        elif self.phase == self.PHASE_FIGHT:
            self._draw_fight_bar(surface)
        elif self.phase == self.PHASE_ACT:
            self._draw_dialogue_box_text(surface, self.typewriter.get_display())
        elif self.phase == self.PHASE_ITEM:
            self._draw_items(surface)
        elif self.phase == self.PHASE_MERCY:
            self._draw_dialogue_box_text(surface, self.typewriter.get_display())
        elif self.phase == self.PHASE_RESULT:
            self._draw_dialogue_box_text(surface, self.typewriter.get_display())
        elif self.phase == self.PHASE_ATTACK:
            self.battle_box.draw(surface)
            self.current_attack.draw(surface)
            self.soul.draw(surface)
        elif self.phase == self.PHASE_SLEEP:
            self._draw_dialogue_above(surface, self.typewriter.get_display())
            self._draw_dialogue_box_text(surface, "...")
        elif self.phase == self.PHASE_ENDING:
            self._draw_dialogue_box_text(surface, self.typewriter.get_display())
        elif self.phase == self.PHASE_GAMEOVER:
            self._draw_gameover(surface)

    def _draw_hud(self, surface):
        draw_text(surface, "CHARA", 50, 508, 16, WHITE)
        draw_text(surface, "LV 19", 180, 508, 16, WHITE)
        draw_text(surface, "HP", 280, 508, 16, WHITE)
        bar_x = 315
        bar_y = 510
        bar_w = 130
        bar_h = 16
        pygame.draw.rect(surface, DARK_RED, (bar_x, bar_y, bar_w, bar_h))
        ratio = max(0, self.soul.hp / self.soul.max_hp)
        pygame.draw.rect(surface, YELLOW, (bar_x, bar_y, int(bar_w * ratio), bar_h))
        draw_text(surface, f"{int(self.soul.hp)} / {self.soul.max_hp}", 455, 508, 16, WHITE)

    def _draw_dialogue_above(self, surface, text):
        box_x = 130
        box_y = 230
        box_w = 540
        box_h = 70
        pygame.draw.rect(surface, BLACK, (box_x, box_y, box_w, box_h))
        pygame.draw.rect(surface, WHITE, (box_x, box_y, box_w, box_h), 2)
        draw_text_wrapped(surface, text, box_x + 18, box_y + 14, box_w - 36, 16, WHITE)

    def _draw_dialogue_box_text(self, surface, text):
        box = self.battle_box
        pygame.draw.rect(surface, BLACK, box.rect)
        pygame.draw.rect(surface, WHITE, box.rect, BOX_BORDER)
        draw_text_wrapped(surface, text, box.left + 15, box.top + 15, box.width - 30, 16, WHITE)

    def _draw_menu(self, surface):
        options_y = 552
        spacing = SCREEN_WIDTH // 4
        for i, option in enumerate(self.menu_options):
            x = 20 + i * spacing
            w = spacing - 15
            border_rect = pygame.Rect(x, options_y, w, 32)
            pygame.draw.rect(surface, ORANGE, border_rect, 2)
            if i == self.menu_index:
                pygame.draw.polygon(
                    surface, YELLOW,
                    [
                        (x - 12, options_y + 10),
                        (x - 2, options_y + 16),
                        (x - 12, options_y + 22),
                    ],
                )
            draw_text(surface, option, x + 10, options_y + 8, 16, ORANGE)

    def _draw_fight_bar(self, surface):
        box = self.battle_box
        pygame.draw.rect(surface, BLACK, box.rect)
        pygame.draw.rect(surface, WHITE, box.rect, BOX_BORDER)
        draw_text(surface, "SANS    1 / 1 HP", box.left + 15, box.top + 10, 14, WHITE)
        bar_y = box.top + 55
        bar_x = box.left + 20
        bar_w = box.width - 40
        bar_h = 32
        pygame.draw.rect(surface, DARK_RED, (bar_x, bar_y, bar_w, bar_h))
        pygame.draw.line(
            surface, WHITE,
            (bar_x + bar_w // 2, bar_y - 3),
            (bar_x + bar_w // 2, bar_y + bar_h + 3),
            2,
        )
        slice_x = bar_x + int(bar_w * self.fight_bar_pos)
        pygame.draw.rect(surface, WHITE, (slice_x - 2, bar_y - 6, 5, bar_h + 12))
        if self.fight_bar_locked:
            label = f"{self.fight_damage}"
            draw_text(
                surface, label,
                box.left + box.width // 2, bar_y + bar_h + 12,
                22, RED, center=True,
            )

    def _draw_items(self, surface):
        box = self.battle_box
        pygame.draw.rect(surface, BLACK, box.rect)
        pygame.draw.rect(surface, WHITE, box.rect, BOX_BORDER)
        if not self.items:
            draw_text(surface, "* Nic nie pozostalo.", box.left + 15, box.top + 15, 16, WHITE)
            return
        max_show = 6
        start = max(0, self.submenu_index - max_show + 1)
        shown = self.items[start : start + max_show]
        for i, (name, heal) in enumerate(shown):
            real_idx = start + i
            y = box.top + 10 + i * 21
            marker = "* " if real_idx == self.submenu_index else "  "
            color = YELLOW if real_idx == self.submenu_index else WHITE
            draw_text(surface, f"{marker}{name}", box.left + 15, y, 14, color)
        draw_text(surface, "[X] - cofnij", box.left + 180, box.bottom - 20, 12, LIGHT_GRAY)

    def _draw_gameover(self, surface):
        surface.fill(BLACK)
        t = pygame.time.get_ticks() // 500
        dots = "." * (t % 4)
        draw_text(
            surface, f"GAME OVER{dots}",
            SCREEN_WIDTH // 2, 200, 40, RED, center=True,
        )
        lines = self.typewriter.get_display().split("\n")
        for i, line in enumerate(lines):
            draw_text(
                surface, line,
                SCREEN_WIDTH // 2, 320 + i * 28, 18, WHITE, center=True,
            )
