import pygame
from pygame.math import Vector2
from maze import maze
from utils import MAZE_WIDTH, HEIGHT

UP, DOWN, LEFT, RIGHT, STOP = (0, -1), (0, 1), (-1, 0), (1, 0), (0, 0)
DIRECTIONS = [UP, DOWN, LEFT, RIGHT]

WALLS = {3, 4, 5, 6, 7, 8, 9}
BLOCKED = WALLS

GRID_ROWS = len(maze)
GRID_COLS = len(maze[0])

TILE_H = (HEIGHT - 100) // GRID_ROWS
TILE_W = MAZE_WIDTH // GRID_COLS


def grid_to_px(rc: int) -> Vector2:
    r, c = rc
    return Vector2(c * TILE_W + TILE_W / 2, r * TILE_H + TILE_H / 2)


def in_bounds(r: int, c: int) -> bool:
    return 0 <= r < GRID_ROWS and 0 <= c < GRID_COLS


def walkable(r: int, c: int) -> bool:
    return in_bounds(r, c) and maze[r][c] not in BLOCKED


PORTAL_PAIRS: dict[tuple[int, int], tuple[int, int]] = {}
for rr in range(GRID_ROWS):
    if walkable(rr, 0) and walkable(rr, GRID_COLS - 1):
        left_rc = (rr, 0)
        right_rc = (rr, GRID_COLS - 1)
        PORTAL_PAIRS[left_rc] = right_rc
        PORTAL_PAIRS[right_rc] = left_rc


class Entity:
    def __init__(self, start_rc, speed=100, radius=10, color=(255, 255, 255), name=None, image=None):
        self.name = name
        self.color = color
        self.radius = radius
        self.image = image
        self.visible = True

        self.grid_rc = start_rc
        self.position = grid_to_px(start_rc)
        self.target_rc = start_rc
        self.direction = STOP
        self.next_dir = STOP
        self.speed = speed
        self.eps = 0.6

    def update(self, dt: float) -> None:
        target_px = grid_to_px(self.target_rc)
        delta = target_px - self.position
        dist = delta.length()

        if dist <= self.eps:
            self.position = target_px
            self.grid_rc = self.target_rc
            self.on_arrive_tile(self.grid_rc)

            if self.next_dir != STOP and self.can_move(self.grid_rc, self.next_dir):
                self.move_one_tile(self.next_dir)
                self.next_dir = STOP
                return

            if self.direction != STOP and self.can_move(self.grid_rc, self.direction):
                self.move_one_tile(self.direction)
                return

            self.direction = STOP
            self.target_rc = self.grid_rc
            return

        if dist > 0:
            step = min(self.speed * dt, dist)
            self.position += delta.normalize() * step

    def can_move(self, rc: int, direction: tuple) -> bool:
        r, c = rc
        dc, dr = direction
        nr, nc = r + dr, c + dc
        return walkable(nr, nc)

    def move_one_tile(self, direction: tuple) -> None:
        self.direction = direction
        r, c = self.grid_rc
        dc, dr = direction
        self.target_rc = (r + dr, c + dc)

    def set_next_direction(self, direction: tuple) -> None:
        if direction != STOP:
            self.next_dir = direction

    def on_arrive_tile(self, rc: int):
        if rc in PORTAL_PAIRS:
            r, c = rc
            if (c == 0 and self.direction == LEFT) or (c == GRID_COLS - 1 and self.direction == RIGHT):
                target_rc = PORTAL_PAIRS[rc]
                self.grid_rc = target_rc
                self.position = grid_to_px(self.grid_rc)
                self.target_rc = self.grid_rc
                if self.can_move(self.grid_rc, self.direction):
                    self.move_one_tile(self.direction)

    def draw(self, surface: pygame.Surface) -> None:
        if not self.visible:
            return
        if self.image:
            rect = self.image.get_rect(center=(int(self.position.x), int(self.position.y)))
            surface.blit(self.image, rect)
        else:
            pygame.draw.circle(surface, self.color,
                               (int(self.position.x), int(self.position.y)),
                               self.radius)
