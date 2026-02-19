import pygame
from pygame.locals import *
from utils import (
    HEIGHT,
    WINDOW_WIDTH,
    MAZE_WIDTH,
    fps,
    BLINKY,
    PINKY,
    INKY,
    CLYDE,
    TILEWIDTH,
    BLINKY_COLOR,
    PINKY_COLOR,
    INKY_COLOR,
    CLYDE_COLOR,
    SCATTER,
    CHASE,
)
from grid import draw_board
from pacman import Pacman
from ghosts import Ghost
from sprites import Spritesheet
from maze import maze, reset_maze
from entity import grid_to_px
from ghosts import Blinky, Pinky, Inky, Clyde
from fruit import Fruit
from ui import UI
from ai_alg import PacmanAI
import os


PLAYER_START_X = MAZE_WIDTH // 2
PLAYER_START_Y = HEIGHT // 2 + 187
PLAYER_SPEED = 3

GHOST_SPEED = 160

HOUSE_GHOST_Y = HEIGHT // 2 - 60
BLINKY_START_Y = HEIGHT // 2 - 160

BLINKY_START_X = MAZE_WIDTH // 2
PINKY_START_X = MAZE_WIDTH // 2
INKY_START_X = MAZE_WIDTH // 2 - 32
CLYDE_START_X = MAZE_WIDTH // 2 + 60

CHERRY_POS_X = MAZE_WIDTH // 2
CHERRY_POS_Y = HEIGHT // 2 + 15
CHERRY_DURATION = 8.0

SCATTER_DURATION = 7.0
CHASE_DURATION = 20.0

PATH_COLORS = {
    BLINKY: BLINKY_COLOR,
    PINKY: PINKY_COLOR,
    INKY: INKY_COLOR,
    CLYDE: CLYDE_COLOR,
}


def main():
    enable_high_dpi()
    pygame.init()
    screen = pygame.display.set_mode((WINDOW_WIDTH, HEIGHT))
    pygame.display.set_caption("Pac-Man Maze")

    clock = pygame.time.Clock()
    running = True

    game_started = False

    score_font = pygame.font.SysFont("courier", 32, bold=True)
    ui = UI(window_width=WINDOW_WIDTH, maze_width=MAZE_WIDTH)

    lives = 5
    game_over = False
    game_won = False
    show_paths = False

    path_algorithm = ui.path_selection

    mode_state = SCATTER
    mode_timer = 0.0

    spritesheet = Spritesheet()
    pacman_icon_large = spritesheet.getImage(10, 0, 2 * TILEWIDTH, 2 * TILEWIDTH)
    LIVES_ICON_SIZE = 35
    pacman_icon = pygame.transform.scale(pacman_icon_large, (LIVES_ICON_SIZE, LIVES_ICON_SIZE))

    fruit = Fruit(spritesheet, (CHERRY_POS_X, CHERRY_POS_Y), duration=CHERRY_DURATION)

    def _count_pellets():
        return sum(1 for r in maze for c in r if c in (1, 2))

    initial_pellet_total = _count_pellets()
    pellets_eaten = 0
    thresholds = {70: False, 170: False}

    player = Pacman(x=PLAYER_START_X, y=PLAYER_START_Y, speed=PLAYER_SPEED)

    player.ai_agent = PacmanAI(ui.ai_selection)

    blinky = Blinky(x=BLINKY_START_X, y=BLINKY_START_Y,
                    speed=GHOST_SPEED, pacman=player)
    pinky = Pinky(x=PINKY_START_X, y=HOUSE_GHOST_Y,
                  speed=GHOST_SPEED, pacman=player)
    inky = Inky(x=INKY_START_X, y=HOUSE_GHOST_Y,
                speed=GHOST_SPEED, pacman=player, blinky=blinky)
    clyde = Clyde(x=CLYDE_START_X, y=HOUSE_GHOST_Y,
                  speed=GHOST_SPEED, pacman=player)

    ghosts = [blinky, pinky, inky, clyde]

    player.ghosts = ghosts

    for g in ghosts:
        g.set_mode(mode_state)
        g.set_path_algorithm(path_algorithm)

    def reset_round():
        nonlocal ghosts_active, mode_state, mode_timer, initial_pellet_total, pellets_eaten, thresholds, game_started

        ghosts_active = False
        player.reset()
        for ghost in ghosts:
            ghost.reset()
            ghost.set_path_algorithm(path_algorithm)

        mode_state = SCATTER
        mode_timer = 0.0

        for ghost in ghosts:
            ghost.set_mode(mode_state)

        fruit.reset()
        game_started = False

    flicker = False
    flicker_timer = 0
    ghosts_active = False

    while running:
        dt = clock.get_time() / 1000.0

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

            if event.type == pygame.MOUSEBUTTONDOWN and not game_started:
                ui.update(event)

                if path_algorithm != ui.path_selection:
                    path_algorithm = ui.path_selection
                    for ghost in ghosts:
                        ghost.set_path_algorithm(path_algorithm)

                player.ai_agent.set_algorithm(ui.ai_selection)

                player.auto_mode = (ui.mode_selection == "AUTO")

            if event.type == pygame.KEYDOWN:

                if event.key == pygame.K_SPACE and not game_started:
                    game_started = True

                    ghosts_active = True

                if event.key == pygame.K_p and game_started:
                    show_paths = not show_paths

                if event.key == pygame.K_r and game_over:
                    reset_maze()
                    lives = 5
                    player.score = 0
                    player.reset()
                    for ghost in ghosts:
                        ghost.reset()
                    ghosts_active = False
                    game_over = False
                    game_won = False
                    initial_pellet_total = _count_pellets()
                    pellets_eaten = 0
                    thresholds = {70: False, 170: False}
                    fruit.reset()
                    game_started = False

        keys = pygame.key.get_pressed()
        if game_started and not game_over:
            if any([keys[K_UP], keys[K_DOWN], keys[K_LEFT], keys[K_RIGHT],
                    keys[K_w], keys[K_s], keys[K_a], keys[K_d]]):
                ghosts_active = True

        flicker_timer += 1
        if flicker_timer > 20:
            flicker = not flicker
            flicker_timer = 0

        if game_started and not game_over:
            player.update(dt)

            if player.power_pellet_eaten:
                for ghost in ghosts:
                    ghost.enter_frightened()
                player.power_pellet_eaten = False

            current_remaining = _count_pellets()
            pellets_eaten = initial_pellet_total - current_remaining

            for t in (70, 170):
                if pellets_eaten >= t and not thresholds[t]:
                    thresholds[t] = True
                    fruit.spawn()

            fruit.update()

        if game_started and ghosts_active and not game_over:

            duration = SCATTER_DURATION if mode_state == SCATTER else CHASE_DURATION
            mode_timer += dt

            if mode_timer >= duration:
                mode_state = CHASE if mode_state == SCATTER else SCATTER
                mode_timer = 0.0
                for ghost in ghosts:
                    ghost.set_mode(mode_state)

            for ghost in ghosts:
                ghost.update(dt)

        if game_started and not game_over:
            for ghost in ghosts:
                if (player.position - ghost.position).length() < (player.radius + ghost.radius):

                    if getattr(ghost, "dead", False):
                        continue

                    if getattr(ghost, "frightened", False):
                        player.score += 200
                        ghost.on_eaten()

                    else:
                        if lives > 1:
                            player.score = max(0, player.score - 500)

                        lives -= 1
                        player.alive = False

                        if lives > 0:
                            reset_round()
                        else:
                            game_over = True
                            game_won = False
                    break

        if game_started and not game_over:
            if not any(cell in (1, 2) for row in maze for cell in row):
                game_over = True
                game_won = True

        screen.fill(0x1A0F19)
        draw_board(screen, MAZE_WIDTH, HEIGHT, 0x42273B, flicker)

        player.draw_player(screen)
        for ghost in ghosts:
            ghost.draw_ghost(screen)

        if show_paths and game_started:
            for ghost in ghosts:
                path = ghost.get_debug_path()
                if len(path) > 1:
                    pts = [grid_to_px(p) for p in path]
                    color = PATH_COLORS[ghost.name]
                    pygame.draw.lines(screen, color, False,
                        [(int(p.x), int(p.y)) for p in pts], 2)

        fruit.draw(screen)

        if fruit.active and player.alive and not game_over:
            add = fruit.check_collision(player)
            if add:
                player.score += add

        score_x = 30
        screen.blit(score_font.render("SCORE", True, (255, 255, 0)), (score_x, HEIGHT - 100))
        screen.blit(score_font.render(str(player.score).zfill(6),
                                      True, (255, 255, 0)), (score_x, HEIGHT - 70))

        screen.blit(
            score_font.render(f"GHOST AI: {path_algorithm.upper()}", True, (255, 255, 255)),
            (WINDOW_WIDTH - 280, HEIGHT - 100)
        )

        lives_x_start = WINDOW_WIDTH - 30 - lives * (LIVES_ICON_SIZE + 8)
        for i in range(lives):
            screen.blit(pacman_icon, (lives_x_start + i * (LIVES_ICON_SIZE + 8), HEIGHT - 70))

        if game_over:
            msg = "YOU WIN! PRESS R TO RESTART" if game_won else "GAME OVER PRESS R TO RESTART"
            col = (0, 255, 0) if game_won else (255, 0, 0)
            txt = score_font.render(msg, True, col)
            screen.blit(txt, txt.get_rect(center=(WINDOW_WIDTH // 2, HEIGHT // 2)))

        ui.draw(screen)

        if not game_started and not game_over:
            msg = score_font.render("PRESS SPACE TO START", True, (255, 255, 0))
            screen.blit(msg, msg.get_rect(center=(MAZE_WIDTH // 2, HEIGHT // 2)))

        pygame.display.flip()
        clock.tick(fps)

    pygame.quit()


def enable_high_dpi():
    os.environ["SDL_VIDEO_ALLOW_HIGHDPI"] = "1"
    try:
        import ctypes
        ctypes.windll.user32.SetProcessDPIAware()
    except:
        pass


if __name__ == "__main__":
    main()
