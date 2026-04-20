import pygame
from constants import WHITE

_fonts = {}


def get_font(size):
    if size not in _fonts:
        try:
            f = pygame.font.SysFont("couriernew,consolas,monospace", size, bold=True)
        except Exception:
            f = pygame.font.Font(None, size)
        _fonts[size] = f
    return _fonts[size]


def draw_text(surface, text, x, y, size=20, color=WHITE, center=False):
    font = get_font(size)
    surf = font.render(text, True, color)
    rect = surf.get_rect()
    if center:
        rect.center = (x, y)
    else:
        rect.topleft = (x, y)
    surface.blit(surf, rect)
    return rect


def draw_text_wrapped(surface, text, x, y, width, size=20, color=WHITE, line_height=None):
    font = get_font(size)
    if line_height is None:
        line_height = size + 6
    lines = []
    for raw_line in text.split("\n"):
        if not raw_line:
            lines.append("")
            continue
        words = raw_line.split(" ")
        current = ""
        for word in words:
            test = current + word + " "
            if font.size(test)[0] > width and current:
                lines.append(current.rstrip())
                current = word + " "
            else:
                current = test
        if current.strip():
            lines.append(current.rstrip())
    for i, line in enumerate(lines):
        surf = font.render(line, True, color)
        surface.blit(surf, (x, y + i * line_height))


class TypeWriter:
    def __init__(self, text, speed=1.6):
        self.text = text
        self.speed = speed
        self.counter = 0.0
        self.done = False

    def update(self):
        if self.counter < len(self.text):
            self.counter += self.speed
            if self.counter >= len(self.text):
                self.counter = len(self.text)
                self.done = True

    def get_display(self):
        return self.text[: int(self.counter)]

    def skip(self):
        self.counter = len(self.text)
        self.done = True

    def reset(self, text, speed=None):
        self.text = text
        if speed is not None:
            self.speed = speed
        self.counter = 0.0
        self.done = False
