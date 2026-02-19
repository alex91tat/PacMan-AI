import pygame
from pygame.math import Vector2
import numpy as np
from utils import *

PELLET_VALUE = 1
POWER_PELLET_VALUE = 2


class Pellet(object):

    def __init__(self, row: int, col: int, is_power: bool = False):
        self.position = Vector2(col * TILEWIDTH, row * TILEHEIGHT)
        self.color = WHITE
        self.is_power = is_power

        self.radius = int(TILEWIDTH * (2 / 16))
        self.points = 10
        self.visible = True

    def render(self, screen: pygame.Surface):
        if self.visible:
            adjust = Vector2(TILEWIDTH, TILEHEIGHT) / 2
            center_pos = self.position + adjust
            pygame.draw.circle(screen, self.color, (int(center_pos.x), int(center_pos.y)), self.radius)


class PowerPellet(Pellet):

    def __init__(self, row: int, col: int):
        Pellet.__init__(self, row, col, is_power=True)

        self.radius = int(TILEWIDTH * (8 / 16))
        self.points = 50
        self.flashTime = 0.2
        self.timer = 0

    def update(self, dt: float):
        self.timer += dt
        if self.timer >= self.flashTime:
            self.visible = not self.visible
            self.timer = 0


class PelletGroup(object):

    def __init__(self, maze_map: list[list[int]]):
        self.maze_map = maze_map
        self.pellet_objects = []
        self.power_pellet_objects = []
        self.num_total_pellets = 0
        self.create_pellet_objects()

    def create_pellet_objects(self):
        rows = len(self.maze_map)
        cols = len(self.maze_map[0])

        for row in range(rows):
            for col in range(cols):
                value = self.maze_map[row][col]

                if value == PELLET_VALUE:
                    self.pellet_objects.append(Pellet(row, col))
                    self.num_total_pellets += 1

                elif value == POWER_PELLET_VALUE:
                    pp = PowerPellet(row, col)
                    self.pellet_objects.append(pp)
                    self.power_pellet_objects.append(pp)
                    self.num_total_pellets += 1

    def get_grid_pos(self, pellet: Pellet) -> tuple[int, int]:
        col = int(pellet.position.x // TILEWIDTH)
        row = int(pellet.position.y // TILEHEIGHT)
        return row, col

    def update(self, dt: float):
        for power_pellet in self.power_pellet_objects:
            row, col = self.get_grid_pos(power_pellet)
            if self.maze_map[row][col] == POWER_PELLET_VALUE:
                power_pellet.update(dt)

    def render(self, screen: pygame.Surface):
        for pellet in self.pellet_objects:
            row, col = self.get_grid_pos(pellet)

            if self.maze_map[row][col] == PELLET_VALUE:
                pellet.render(screen)
            elif self.maze_map[row][col] == POWER_PELLET_VALUE and pellet.is_power:
                pellet.render(screen)