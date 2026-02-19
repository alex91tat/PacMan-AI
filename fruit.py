import pygame
from utils import TILEWIDTH
from pygame.math import Vector2

class Fruit:
    def __init__(self, spritesheet, center, duration=8.0):

        self.image = spritesheet.getImage(16, 8, 2 * TILEWIDTH, 2 * TILEWIDTH)

        cx = min(center[0], 900 - TILEWIDTH)

        self.pos = Vector2(cx, center[1])

        self.radius = TILEWIDTH // 2
        self.duration = duration
        self.active = False
        self.spawn_time = 0.0

    def spawn(self, now=None):
        self.active = True
        self.spawn_time = pygame.time.get_ticks() / 1000.0 if now is None else now

    def update(self, now=None):
        if not self.active:
            return

        t = pygame.time.get_ticks() / 1000.0 if now is None else now
        if (t - self.spawn_time) > self.duration:
            self.reset()

    def check_collision(self, player):
        if not self.active or not getattr(player, "alive", True):
            return 0

        d = (player.position - self.pos).length()

        if d < (player.radius + self.radius):
            self.reset()
            return 100

        return 0

    def draw(self, screen):
        if not self.active:
            return
        rect = self.image.get_rect(center=(int(self.pos.x), int(self.pos.y)))
        screen.blit(self.image, rect)

    def reset(self):
        self.active = False
        self.spawn_time = 0.0
