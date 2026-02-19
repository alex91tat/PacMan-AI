import random
import math
from collections import deque
import pygame
from pygame.math import Vector2

from entity import (
    Entity, grid_to_px, TILE_W, TILE_H,
    walkable, GRID_ROWS, GRID_COLS,
    UP, DOWN, LEFT, RIGHT, STOP
)

from sprites import GhostSprites
from maze import maze
from utils import BLINKY, PINKY, INKY, CLYDE, SCATTER, CHASE
from search import bfs, dfs, a_star


ALGORITHM_MAP = {
    "dfs": dfs,
    "bfs": bfs,
    "a_star": a_star,
}


def clamp_to_grid(rc):
    r, c = rc
    r = max(0, min(GRID_ROWS - 1, r))
    c = max(0, min(GRID_COLS - 1, c))
    return (r, c)


def direction_from_tiles(src, dst):
    sr, sc = src
    dr, dc = dst
    delta_r = dr - sr
    delta_c = dc - sc

    if delta_r == -1 and delta_c == 0:
        return UP
    if delta_r == 1 and delta_c == 0:
        return DOWN
    if delta_r == 0 and delta_c == -1:
        return LEFT
    if delta_r == 0 and delta_c == 1:
        return RIGHT
    return STOP


def manhattan_distance(a, b):
    return abs(a[0] - b[0]) + abs(a[1] - b[1])


def nearest_walkable(rc):
    r, c = rc
    if walkable(r, c):
        return rc

    visited = {rc}
    queue = deque([rc])

    while queue:
        cr, cc = queue.popleft()
        if walkable(cr, cc):
            return (cr, cc)
        for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            nr, nc = cr + dr, cc + dc
            if 0 <= nr < GRID_ROWS and 0 <= nc < GRID_COLS and (nr, nc) not in visited:
                visited.add((nr, nc))
                queue.append((nr, nc))

    return rc


def rowcol_delta(direction):
    dx, dy = direction
    return dy, dx


def px_to_grid(x, y):
    return (int(y // TILE_H), int(x // TILE_W))


def opposite(direction):
    dx, dy = direction
    return (-dx, -dy)


class Ghost(Entity):
    def __init__(self, x, y, speed, name, pacman=None, blinky=None):
        start_rc = px_to_grid(x, y)
        super().__init__(start_rc=start_rc, speed=speed, radius=10, name=name)

        self.start_rc = start_rc
        self.start_position = Vector2(x, y)

        self.position = Vector2(x, y)
        self.grid_rc = start_rc
        self.target_rc = start_rc

        self.name = name
        self.pacman = pacman
        self.blinky = blinky

        self.goal = grid_to_px(start_rc)

        self.release_delay = 0
        self.release_timer = 0
        self.released = False
        self.has_left_house = False

        self.house_path = []

        try:
            self.sprites = GhostSprites(self)
            self.image = self.sprites.getStartImage()
        except Exception:
            self.sprites = None
            self.image = None

        self.post_release_path = None
        self.post_release_index = 0
        self.follow_post_release = False

        self.frightened = False
        self.frightened_timer = 0.0
        self.frightened_duration = 8.0
        self.dead = False
        self.normal_speed = speed

        self.mode = SCATTER
        self.scatter_target = self.start_rc
        self.path_algorithm = "dfs"
        self.path_tiles = []
        self.debug_path = []
        self.last_pacman_rc = None
        self.path_recompute_timer = 0.0
        self.path_recompute_interval = 0.25 

    
    def can_move(self, rc, direction):
        r, c = rc
        dr, dc = rowcol_delta(direction)
        nr, nc = r + dr, c + dc

        if not (0 <= nr < GRID_ROWS and 0 <= nc < GRID_COLS):
            return False

        tile = maze[nr][nc]

        if tile == 9:
            if not self.has_left_house or self.dead:
                return True
            return False

        return walkable(nr, nc)

    
    def set_post_release_path(self, path):
        if path:
            self.post_release_path = list(path)
            self.post_release_index = 0
            self.follow_post_release = False
        else:
            self.post_release_path = None
            self.post_release_index = 0
            self.follow_post_release = False

    def set_mode(self, mode):
        if mode not in (SCATTER, CHASE):
            return

        self.mode = mode
        if mode == SCATTER:
            self.clear_path()
            self.goal = grid_to_px(self.scatter_target)
        elif mode == CHASE:
            self.last_pacman_rc = None
            self.recompute_path(force=True)

    def set_path_algorithm(self, name):
        if name not in ALGORITHM_MAP:
            return
        if self.path_algorithm == name:
            return
        self.path_algorithm = name
        self.last_pacman_rc = None
        if self.mode == CHASE:
            self.recompute_path(force=True)

    def get_pathfinder(self):
        return ALGORITHM_MAP.get(self.path_algorithm, dfs)

    def clear_path(self):
        self.path_tiles = []
        self.debug_path = []

    def get_chase_target(self):
        if not self.pacman:
            return self.grid_rc
        return px_to_grid(self.pacman.position.x, self.pacman.position.y)

    def get_blocked_tiles(self, target_rc):
        return None

    def _pacman_direction(self):
        if not self.pacman:
            return STOP
        if self.pacman.direction != STOP:
            return self.pacman.direction
        if getattr(self.pacman, "next_dir", STOP) != STOP:
            return self.pacman.next_dir
        if getattr(self.pacman, "anim_direction", STOP) != STOP:
            return self.pacman.anim_direction
        return STOP

    def recompute_path(self, force=False):
        if self.mode != CHASE or self.dead or self.frightened or not self.pacman:
            return

        pac_rc = clamp_to_grid(self.get_chase_target())
        if not force and self.last_pacman_rc == pac_rc and self.path_tiles:
            return

        start_rc = self.target_rc if self.direction != STOP else self.grid_rc
        pathfinder = self.get_pathfinder()
        blocked = self.get_blocked_tiles(pac_rc)
        path = pathfinder(maze, start_rc, pac_rc, blocked)

        if not path or len(path) < 2:
            self.clear_path()
            return

        self.path_tiles = path[1:]
        visual_path = [self.grid_rc]
        if start_rc != self.grid_rc:
            visual_path.append(start_rc)
        visual_path.extend(path[1:])
        self.debug_path = visual_path
        self.last_pacman_rc = px_to_grid(self.pacman.position.x, self.pacman.position.y)

        if self.direction == STOP:
            self._advance_along_path()

    def _advance_along_path(self):
        if not self.path_tiles:
            self.direction = STOP
            self.target_rc = self.grid_rc
            return

        next_rc = self.path_tiles.pop(0)
        move_dir = direction_from_tiles(self.grid_rc, next_rc)
        if move_dir != STOP and self.can_move(self.grid_rc, move_dir):
            self.move_one_tile(move_dir)
        else:
            self.clear_path()

    def get_debug_path(self):
        if self.mode != CHASE or not self.debug_path:
            return []
        return self.debug_path[:]


    def neighbors(self, rc):
        r, c = rc
        out = {}

        for d in (LEFT, RIGHT, UP, DOWN):
            if self.can_move(rc, d):
                dr, dc = rowcol_delta(d)
                out[d] = (r + dr, c + dc)

        return out

    
    def goalDirection(self):
        neigh = self.neighbors(self.grid_rc)
        if not neigh:
            return STOP

        forbid = opposite(self.direction) if self.direction != STOP else None

        if self.frightened and not self.dead:
            pac_rc = None
            if self.pacman is not None:
                pac_rc = px_to_grid(self.pacman.position.x, self.pacman.position.y)

            if pac_rc is not None:
                gr, gc = self.grid_rc
                pr, pc = pac_rc
                dr = pr - gr
                dc = pc - gc

                if abs(dr) >= abs(dc):
                    dir_to_pac = DOWN if dr > 0 else UP
                else:
                    dir_to_pac = RIGHT if dc > 0 else LEFT
            else:
                dir_to_pac = None

            candidates = list(neigh.keys())

            if dir_to_pac in candidates:
                candidates.remove(dir_to_pac)

            if not candidates:
                candidates = list(neigh.keys())

            if dir_to_pac is not None:
                opposite_dir = opposite(dir_to_pac)
                if opposite_dir in candidates:
                    return opposite_dir

            return random.choice(candidates) if candidates else STOP

        if self.dead:
            self.goal = grid_to_px(self.start_rc)

        best_dir = None
        best_dist = math.inf

        for d, rc in neigh.items():
            if d == forbid and len(neigh) > 1:
                continue

            dist = (grid_to_px(rc) - self.goal).length_squared()
            if dist < best_dist:
                best_dist = dist
                best_dir = d

        return best_dir if best_dir else STOP


    def on_arrive_tile(self, rc):
        r, c = rc

        if maze[r][c] == 9:
            self.has_left_house = True

        if self.dead:
            if rc == self.start_rc:
                self.dead = False
                self.frightened = False
                self.frightened_timer = 0.0
                self.speed = self.normal_speed
                self.released = False
                self.release_timer = 0
                self.has_left_house = False
                self.follow_post_release = False
                self.post_release_index = 0
                self.direction = STOP
                self.target_rc = self.grid_rc
            else:
                self.goal = grid_to_px(self.start_rc)
                d = self.goalDirection()
                if d != STOP and self.can_move(self.grid_rc, d):
                    self.move_one_tile(d)
            return

        if not self.released and not self.follow_post_release:
            exit_target = self.house_path[0]
            self.goal = grid_to_px(exit_target)

            d = self.goalDirection()
            if d != STOP:
                self.move_one_tile(d)
            return

        if self.follow_post_release and self.post_release_path:

            path = self.post_release_path

            if rc == path[self.post_release_index]:
                self.post_release_index += 1

                if self.post_release_index >= len(path):
                    self.follow_post_release = False
                    self.direction = STOP
                    self.target_rc = self.grid_rc
                    return

            next_target = path[self.post_release_index]
            self.goal = grid_to_px(next_target)

            d = self.goalDirection()
            if d != STOP and self.can_move(self.grid_rc, d):
                self.move_one_tile(d)
            return

        if self.mode == CHASE and not self.dead and not self.frightened:
            if not self.path_tiles:
                self.recompute_path(force=True)
            self._advance_along_path()
            return

        if self.mode == SCATTER:
            d = self.goalDirection()
            if d != STOP and self.can_move(self.grid_rc, d):
                self.move_one_tile(d)
                return

        if self.frightened and not self.dead:
            d = self.goalDirection()
            if d != STOP and self.can_move(self.grid_rc, d):
                self.move_one_tile(d)
                return

        self.direction = STOP
        self.target_rc = self.grid_rc

    def update(self, dt):
        prev_released = self.released

        if self.frightened and not self.dead:
            self.frightened_timer -= dt
            if self.frightened_timer <= 0:
                self.exit_frightened()

        if not self.released:
            self.release_timer += dt
            if self.release_timer >= self.release_delay:
                self.released = True

        if self.released and not prev_released and self.post_release_path:
            self.follow_post_release = True
            self.post_release_index = 0
            first_target = self.post_release_path[0]
            self.goal = grid_to_px(first_target)

        if self.mode == CHASE and not self.dead and not self.frightened and self.pacman:
            self.path_recompute_timer += dt
            pac_rc = clamp_to_grid(px_to_grid(self.pacman.position.x, self.pacman.position.y))
            
            if self.last_pacman_rc != pac_rc and self.path_recompute_timer >= self.path_recompute_interval:
                self.recompute_path()
                self.path_recompute_timer = 0.0
            elif not self.path_tiles and self.direction == STOP:
                self.recompute_path(force=True)
                self.path_recompute_timer = 0.0

        super().update(dt)

        if self.sprites:
            self.sprites.update(dt)

    def draw_ghost(self, surf):
        if self.image:
            rect = self.image.get_rect(center=self.position)
            surf.blit(self.image, rect)
        else:
            pygame.draw.circle(
                surf, (255, 0, 0),
                (int(self.position.x), int(self.position.y)),
                self.radius
            )

    def enter_frightened(self, duration: float = None):
        if self.dead:
            return
        self.frightened = True
        dur = duration if duration is not None else self.frightened_duration
        if self.frightened_timer > 0:
            self.frightened_timer += dur
        else:
            self.frightened_timer = dur
        self.speed = self.normal_speed * 0.5
        self.clear_path()

    def exit_frightened(self):
        self.frightened = False
        self.frightened_timer = 0.0
        self.speed = self.normal_speed
        self.last_pacman_rc = None

    def on_eaten(self):
        curr_rc = px_to_grid(self.position.x, self.position.y)
        self.grid_rc = curr_rc
        self.target_rc = curr_rc
        self.position = grid_to_px(curr_rc)

        self.dead = True
        self.frightened = False
        self.frightened_timer = 0.0
        self.speed = self.normal_speed * 1.5
        self.goal = grid_to_px(self.start_rc)
        self.direction = STOP
        self.next_dir = STOP
        self.clear_path()
        self.last_pacman_rc = None

    def reset(self):
        self.grid_rc = self.start_rc
        self.target_rc = self.start_rc
        self.position = Vector2(self.start_position.x, self.start_position.y)
        self.direction = STOP
        self.next_dir = STOP
        self.released = False
        self.release_timer = 0
        self.has_left_house = False
        self.follow_post_release = False
        self.post_release_index = 0
        self.frightened = False
        self.frightened_timer = 0.0
        self.dead = False
        self.speed = self.normal_speed
        self.mode = SCATTER
        self.goal = grid_to_px(self.scatter_target)
        self.clear_path()
        self.last_pacman_rc = None
        self.path_recompute_timer = 0.0

class Blinky(Ghost):
    def __init__(self, x, y, speed, pacman=None):
        super().__init__(x, y, speed, BLINKY, pacman)

        self.release_delay = 0
        self.house_path = [(13, 14)]
        self.set_post_release_path([(9,16),(9,19),(6,19),(6,22),(2,22),(2,27),(6,27),(6,22)])
        self.scatter_target = nearest_walkable((0, GRID_COLS - 3))
        self.goal = grid_to_px(self.scatter_target)


class Pinky(Ghost):
    def __init__(self, x, y, speed, pacman=None):
        super().__init__(x, y, speed, PINKY, pacman)

        self.release_delay = 4
        self.house_path = [(14,14),(13,14),(12,14)]
        self.set_post_release_path([(9,13),(9,10),(6,10),(6,7),(6,2),(2,2),(2,7),(6,7)])
        self.scatter_target = nearest_walkable((0, 2))
        self.goal = grid_to_px(self.scatter_target)

    def get_chase_target(self):
        pac_rc = super().get_chase_target()
        direction = self._pacman_direction()
        if direction == STOP:
            return pac_rc
        dr, dc = rowcol_delta(direction)
        target = (pac_rc[0] + dr * 4, pac_rc[1] + dc * 4)
        return nearest_walkable(clamp_to_grid(target))

    def get_blocked_tiles(self, target_rc):
        if not self.pacman:
            return None
        pac_rc = px_to_grid(self.pacman.position.x, self.pacman.position.y)
        if pac_rc == target_rc:
            return None
        return {pac_rc}


class Inky(Ghost):
    def __init__(self, x, y, speed, pacman=None, blinky=None):
        super().__init__(x, y, speed, INKY, pacman, blinky)

        self.release_delay = 7
        self.house_path = [(14,14),(13,14),(12,14)]

        self.set_post_release_path([
            (12,15), (12,19), (21,19), (21,22),
            (27,22), (27,27), (30,27), (30,16),
            (27,16), (27,19), (24,19), (24,22)
        ])
        self.scatter_target = nearest_walkable((GRID_ROWS - 2, GRID_COLS - 2))
        self.goal = grid_to_px(self.scatter_target)

    def get_chase_target(self):
        pac_rc = super().get_chase_target()
        direction = self._pacman_direction()
        dr, dc = rowcol_delta(direction) if direction != STOP else (0, 0)
        ahead = (pac_rc[0] + dr * 2, pac_rc[1] + dc * 2)
        blinky_rc = self.blinky.grid_rc if self.blinky else pac_rc
        vector = (ahead[0] - blinky_rc[0], ahead[1] - blinky_rc[1])
        target = (ahead[0] + vector[0], ahead[1] + vector[1])
        return nearest_walkable(clamp_to_grid(target))


class Clyde(Ghost):
    def __init__(self, x, y, speed, pacman=None):
        super().__init__(x, y, speed, CLYDE, pacman)

        self.release_delay = 10
        self.house_path = [(14,14),(13,14),(12,14)]

        self.set_post_release_path([
            (12,14),(12,10),(21,10),(21,7),
            (27,7), (27,2), (30,2), (30,13),
            (27,13), (27,10), (24,10), (24,7)
        ])

        self.scatter_target = nearest_walkable((GRID_ROWS - 2, 1))
        self.goal = grid_to_px(self.scatter_target)

    def get_chase_target(self):
        pac_rc = super().get_chase_target()
        if manhattan_distance(self.grid_rc, pac_rc) <= 8:
            return pac_rc
        return self.scatter_target