import pygame
from pygame.math import Vector2

from utils import UP, DOWN, LEFT, RIGHT, TILEWIDTH, MAZE_WIDTH, HEIGHT
from sprites import PacmanSprites
from entity import Entity, TILE_W, TILE_H, grid_to_px, STOP
from maze import maze


def px_to_grid(x: int, y: int) -> tuple[int, int]:
    r = int(y // TILE_H)
    c = int(x // TILE_W)
    return (r, c)


CELL_ROWS = len(maze)
CELL_COLS = len(maze[0])
CELL_H = (HEIGHT - 100) // CELL_ROWS
CELL_W = MAZE_WIDTH // CELL_COLS


class Pacman(Entity):
    def __init__(self, x, y, speed):
        start_rc = px_to_grid(x, y)
        speed_pps = speed * 60

        super().__init__(start_rc=start_rc, speed=speed_pps, radius=10, name="pacman")

        self.start_rc = start_rc
        self.start_position = Vector2(x, y)
        self.position = Vector2(x, y)

        self.dir_vectors_map = {
            LEFT: (-1, 0),
            RIGHT: (1, 0),
            UP: (0, -1),
            DOWN: (0, 1),
            STOP: (0, 0),
        }

        self.vector_to_constant = {v: k for k, v in self.dir_vectors_map.items()}

        self.alive = True
        self.anim_direction = STOP

        self.score = 0
        self.power_pellet_eaten = False

        self.sprites = PacmanSprites(self)
        self.image = self.sprites.getStartImage()
        self.rect = self.image.get_rect(center=(self.position.x, self.position.y))

        self.ai_agent = None
        self.auto_mode = False
        self.ghosts = None  

    def build_gamestate(self):
        ghost_states = []
        if self.ghosts:
            for g in self.ghosts:
                rc = (int(g.position.y // TILE_H), int(g.position.x // TILE_W))
                ghost_states.append((rc, getattr(g, "frightened", False)))

        pellets_left = sum(1 for r in maze for c in r if c in (1, 2))

        return {
            "pac_rc": self.grid_rc,
            "ghost_states": ghost_states,
            "pellets_left": pellets_left
        }


    def handle_input(self) -> None:
        keys = pygame.key.get_pressed()
        new_direction_constant = STOP

        if keys[pygame.K_LEFT]:
            new_direction_constant = LEFT
        elif keys[pygame.K_RIGHT]:
            new_direction_constant = RIGHT
        elif keys[pygame.K_UP]:
            new_direction_constant = UP
        elif keys[pygame.K_DOWN]:
            new_direction_constant = DOWN

        if new_direction_constant != STOP:
            entity_dir_vector = self.dir_vectors_map[new_direction_constant]
            self.set_next_direction(entity_dir_vector)

    def eat_pellet_if_present(self) -> None:
        col = int(self.position.x // CELL_W)
        row = int(self.position.y // CELL_H)

        if 0 <= row < CELL_ROWS and 0 <= col < CELL_COLS:
            if maze[row][col] == 1:
                maze[row][col] = 0
                self.score += 10
            elif maze[row][col] == 2:
                maze[row][col] = 0
                self.score += 50
                self.power_pellet_eaten = True

    def reset(self) -> None:
        self.grid_rc = self.start_rc
        self.target_rc = self.start_rc
        self.position = Vector2(self.start_position.x, self.start_position.y)
        self.direction = STOP
        self.next_dir = STOP
        self.alive = True
        self.anim_direction = STOP
        self.sprites.reset()

    def update(self, dt: float, skip_input: bool = False) -> None:
        if not skip_input:
            if self.auto_mode and self.ai_agent:
                state = self.build_gamestate()
                ai_dir = self.ai_agent.compute_action(state)
                move_vec = self.dir_vectors_map.get(ai_dir, (0, 0))
                self.set_next_direction(move_vec)
            else:
                self.handle_input()

        super().update(dt)

        current_entity_dir_vec = self.direction
        self.anim_direction = self.vector_to_constant.get(current_entity_dir_vec, STOP)
        self.direction = self.anim_direction

        self.sprites.update(dt)
        self.rect.center = (int(self.position.x), int(self.position.y))

        self.eat_pellet_if_present()
        self.direction = current_entity_dir_vec

    def draw_player(self, screen: pygame.Surface) -> None:
        screen.blit(self.image, self.rect)
