import pygame
from animation import Animator
from utils import *

BASETILEWIDTH = 16
BASETILEHEIGHT = 16
DEATH = 5


class Spritesheet:
    def __init__(self):
        self.sheet = pygame.image.load("spritesheet_mspacman.png").convert()
        trans = self.sheet.get_at((0, 0))
        self.sheet.set_colorkey(trans)

        width = int(self.sheet.get_width() / BASETILEWIDTH * TILEWIDTH)
        height = int(self.sheet.get_height() / BASETILEHEIGHT * TILEHEIGHT)
        self.sheet = pygame.transform.scale(self.sheet, (width, height))

    def getImage(self, x, y, w, h):
        self.sheet.set_clip(pygame.Rect(x * TILEWIDTH, y * TILEHEIGHT, w, h))
        return self.sheet.subsurface(self.sheet.get_clip())


class PacmanSprites(Spritesheet):
    def __init__(self, entity):
        super().__init__()
        self.entity = entity
        self.entity.image = self.getStartImage()
        self.animations = {}
        self.defineAnimations()
        self.stopimage = (8, 0)

    def defineAnimations(self):
        self.animations[LEFT] = Animator(((8,0),(0,0),(0,2),(0,0)))
        self.animations[RIGHT] = Animator(((10,0),(2,0),(2,2),(2,0)))
        self.animations[UP] = Animator(((10,2),(6,0),(6,2),(6,0)))
        self.animations[DOWN] = Animator(((8,2),(4,0),(4,2),(4,0)))
        self.animations[DEATH] = Animator(
            ((0,12),(2,12),(4,12),(6,12),(8,12),(10,12),
             (12,12),(14,12),(16,12),(18,12),(20,12)),
            speed=6, loop=False)

    def update(self, dt):
        d = self.entity.direction
        if self.entity.alive:
            if d in self.animations:
                self.entity.image = self.getImage(*self.animations[d].update(dt))
                self.stopimage = self.animations[d].frames[0]
            elif d == STOP:
                self.entity.image = self.getImage(*self.stopimage)
        else:
            self.entity.image = self.getImage(*self.animations[DEATH].update(dt))

    def reset(self):
        for anim in self.animations.values():
            anim.reset()

    def getStartImage(self):
        return self.getImage(8, 0)

    def getImage(self, x, y):
        return super().getImage(x, y, 2*TILEWIDTH, 2*TILEHEIGHT)


class GhostSprites(Spritesheet):
    def __init__(self, entity):
        super().__init__()
        self.entity = entity

        self.x = {
            BLINKY: 0,
            PINKY: 2,
            INKY: 4,
            CLYDE: 6
        }

        self.entity.image = self.getStartImage()

    def update(self, dt):
        gx = self.x[self.entity.name]
        d = self.entity.direction

        if hasattr(self.entity, "dead") and self.entity.dead:
            eyes_x = 8
            if d == UP:
                self.entity.image = self.getImage(eyes_x, 4)
            elif d == DOWN:
                self.entity.image = self.getImage(eyes_x, 6)
            elif d == LEFT:
                self.entity.image = self.getImage(eyes_x, 8)
            elif d == RIGHT:
                self.entity.image = self.getImage(eyes_x, 10)
            else:
                self.entity.image = self.getImage(eyes_x, 4)
            return

        if hasattr(self.entity, "frightened") and self.entity.frightened:
            frightened_x = 10
            self.entity.image = self.getImage(frightened_x, 4)
            return

        if d == UP:
            self.entity.image = self.getImage(gx, 4)
        elif d == DOWN:
            self.entity.image = self.getImage(gx, 6)
        elif d == LEFT:
            self.entity.image = self.getImage(gx, 8)
        elif d == RIGHT:
            self.entity.image = self.getImage(gx, 10)
        else:
            self.entity.image = self.getStartImage()

    def getStartImage(self):
        gx = self.x[self.entity.name]
        return self.getImage(gx, 4)

    def getImage(self, x, y):
        return super().getImage(x, y, 2*TILEWIDTH, 2*TILEHEIGHT)


class FruitSprites(Spritesheet):
    def __init__(self, entity, level):
        Spritesheet.__init__(self)
        self.entity = entity
        self.fruits = {0: (16, 8)}
        self.entity.image = self.getStartImage(0)

    def getStartImage(self, key):
        return self.getImage(*self.fruits[key])

    def getImage(self, x, y):
        return Spritesheet.getImage(self, x, y, 2*TILEWIDTH, 2*TILEHEIGHT)