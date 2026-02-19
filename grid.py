import pygame
import math
from maze import maze
from utils import MAZE_WIDTH

PI = math.pi

def draw_board(screen: "Surface", width: int, height: int, color: int, flicker: bool) -> None:
    width = MAZE_WIDTH

    num1 = (height - 100) // 32
    num2 = width // 30

    for i in range(len(maze)):
        for j in range(len(maze[i])):
            cell = maze[i][j]

            if cell == 1:
                pygame.draw.circle(
                    screen, "white",
                    (j * num2 + (0.5 * num2), i * num1 + (0.5 * num1)),
                    4
                )

            if cell == 2 and not flicker:
                pygame.draw.circle(
                    screen, "white",
                    (j * num2 + (0.5 * num2), i * num1 + (0.5 * num1)),
                    10
                )

            if cell == 3:
                pygame.draw.line(
                    screen, color,
                    (j * num2 + (0.5 * num2), i * num1),
                    (j * num2 + (0.5 * num2), i * num1 + num1),
                    3
                )

            if cell == 4:
                pygame.draw.line(
                    screen, color,
                    (j * num2, i * num1 + (0.5 * num1)),
                    (j * num2 + num2, i * num1 + (0.5 * num1)),
                    3
                )

            if cell == 5:
                pygame.draw.arc(
                    screen, color,
                    [(j * num2 - (num2 * 0.4)) - 2,
                     (i * num1 + (0.5 * num1)), num2, num1],
                    0, PI / 2, 3
                )

            if cell == 6:
                pygame.draw.arc(
                    screen, color,
                    [(j * num2 + (num2 * 0.5)),
                     (i * num1 + (0.5 * num1)), num2, num1],
                    PI / 2, PI, 3
                )

            if cell == 7:
                pygame.draw.arc(
                    screen, color,
                    [(j * num2 + (num2 * 0.5)),
                     (i * num1 - (0.4 * num1)), num2, num1],
                    PI, 3 * PI / 2, 3
                )

            if cell == 8:
                pygame.draw.arc(
                    screen, color,
                    [(j * num2 - (num2 * 0.4)) - 2,
                     (i * num1 - (0.4 * num1)), num2, num1],
                    3 * PI / 2, 2 * PI, 3
                )

            if cell == 9:
                pygame.draw.line(
                    screen, "white",
                    (j * num2, i * num1 + (0.5 * num1)),
                    (j * num2 + num2, i * num1 + (0.5 * num1)),
                    3
                )
