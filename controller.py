import asyncio
import pygame
from constants import (
    SCREEN_WIDTH, SCREEN_HEIGHT, FPS, TITLE, BLACK, WHITE, LIGHT_GRAY, YELLOW, RED,
)
from battle import Battle
from overworld import Overworld
from utils import draw_text, TypeWriter


class GameController:
    def __init__(self):
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption(TITLE)
        self.clock = pygame.time.Clock()
        self.running = True
        self.state = "title"
        self.overworld = None
        self.battle = None
        self.end_text = None
        self.title_text = TypeWriter(
            "* Czujesz przypływ Determinacji.\n\n[Z] aby rozpoczac",
            speed=0.8,
        )
        self.title_flash = 0
        self.ending_type = None

    async def run(self):
        while self.running:
            self.clock.tick(FPS)
            self._handle_events()
            self._update()
            self._draw()
            pygame.display.flip()
            await asyncio.sleep(0)

    def _handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
                return
            if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                self.running = False
                return
            if self.state == "title":
                if event.type == pygame.KEYDOWN and event.key in (pygame.K_z, pygame.K_RETURN, pygame.K_SPACE):
                    if self.title_text.done:
                        self._start_game()
                    else:
                        self.title_text.skip()
            elif self.state == "overworld":
                self.overworld.handle_event(event)
            elif self.state == "battle":
                self.battle.handle_event(event)
            elif self.state == "ending":
                if event.type == pygame.KEYDOWN and event.key in (pygame.K_z, pygame.K_RETURN, pygame.K_SPACE):
                    if self.end_text.done:
                        self._start_game()
                    else:
                        self.end_text.skip()

    def _update(self):
        keys = pygame.key.get_pressed()
        if self.state == "title":
            self.title_text.update()
            self.title_flash += 1
        elif self.state == "overworld":
            self.overworld.update(keys)
        elif self.state == "battle":
            self.battle.update(keys)
        elif self.state == "ending":
            self.end_text.update()

    def _draw(self):
        if self.state == "title":
            self._draw_title()
        elif self.state == "overworld":
            self.overworld.draw(self.screen)
        elif self.state == "battle":
            self.battle.draw(self.screen)
        elif self.state == "ending":
            self._draw_ending()

    def _draw_title(self):
        self.screen.fill(BLACK)
        draw_text(self.screen, "UNDERTALE", SCREEN_WIDTH // 2, 110, 64, WHITE, center=True)
        draw_text(self.screen, "- Sans Fight -", SCREEN_WIDTH // 2, 180, 26, WHITE, center=True)
        import pygame as _pg
        cx = SCREEN_WIDTH // 2
        cy = 280
        s = 20
        _pg.draw.circle(self.screen, RED, (cx - s // 2, cy - 4), s // 2)
        _pg.draw.circle(self.screen, RED, (cx + s // 2, cy - 4), s // 2)
        _pg.draw.polygon(self.screen, RED, [
            (cx - s, cy),
            (cx + s, cy),
            (cx, cy + s),
        ])
        lines = self.title_text.get_display().split("\n")
        for i, line in enumerate(lines):
            draw_text(
                self.screen, line,
                SCREEN_WIDTH // 2, 350 + i * 28, 18, WHITE, center=True,
            )
        draw_text(
            self.screen, "Sterowanie:",
            SCREEN_WIDTH // 2, 460, 15, LIGHT_GRAY, center=True,
        )
        draw_text(
            self.screen,
            "WSAD / Strzalki = ruch  |  Z / Spacja = wybor",
            SCREEN_WIDTH // 2, 485, 14, LIGHT_GRAY, center=True,
        )
        draw_text(
            self.screen,
            "X = cofnij  |  ESC = wyjscie",
            SCREEN_WIDTH // 2, 505, 14, LIGHT_GRAY, center=True,
        )
        if (self.title_flash // 30) % 2 == 0 and self.title_text.done:
            draw_text(
                self.screen, "Nacisnij Z",
                SCREEN_WIDTH // 2, 555, 18, YELLOW, center=True,
            )

    def _start_game(self):
        self.overworld = Overworld(self)
        self.battle = None
        self.state = "overworld"
        self.ending_type = None

    def start_battle(self):
        self.battle = Battle(self)
        self.state = "battle"

    def save_heal(self):
        pass  # Placeholder for save state if extending later

    def player_lost(self):
        self._start_game()

    def player_wins_pacifist(self):
        self.ending_type = "pacifist"
        self.end_text = TypeWriter(
            "* KONIEC - SCIEZKA MILOSIERDZIA *\n\n"
            "* Oszczedziles Sansa.\n"
            "* Sans nie zginal dzisiaj.\n"
            "* Dostajesz w darze... nic.\n"
            "* ...ale zdobywasz cos o wiele\n  cenniejszego niz LV.\n\n"
            "sans: heh... dzieki, stary.\n\n"
            "[Z] powrot do gry",
            speed=0.8,
        )
        self.state = "ending"

    def player_wins_genocide(self):
        self.ending_type = "genocide"
        self.end_text = TypeWriter(
            "* KONIEC - SCIEZKA ZAGLADY *\n\n"
            "* Zabiles Sansa we snie.\n"
            "* Papyrus byl twoim przyjacielem.\n"
            "* Teraz jestes sam.\n\n"
            "* ...\n"
            "* Mysle, ze i tak nie slyszysz.\n\n"
            "[Z] powrot do gry",
            speed=0.8,
        )
        self.state = "ending"

    def _draw_ending(self):
        self.screen.fill(BLACK)
        lines = self.end_text.get_display().split("\n")
        color = (255, 220, 100) if self.ending_type == "pacifist" else (180, 40, 40)
        for i, line in enumerate(lines):
            draw_text(
                self.screen, line,
                SCREEN_WIDTH // 2, 80 + i * 28, 18, color, center=True,
            )
