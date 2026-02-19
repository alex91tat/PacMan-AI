from collections import deque
import heapq


def get_neighbours(maze: list[list[int]], position: tuple[int, int],blocked: set[tuple[int, int]] | None = None) -> list[tuple[int, int]]:
    directions = [(1, 0), (-1, 0), (0, 1), (0, -1)]
    neighbors = []
    walls = {3, 4, 5, 6, 7, 8}

    for direction in directions:
        row, col = position[0] + direction[0], position[1] + direction[1]
        if 0 <= row < len(maze) and 0 <= col < len(maze[0]):
            if maze[row][col] in walls:
                continue
            if blocked and (row, col) in blocked:
                continue
            neighbors.append((row, col))

    return neighbors


def bfs(maze: list[list[int]], start: tuple[int, int], target: tuple[int, int], blocked: set[tuple[int, int]] | None = None) -> list[tuple[int, int]] | None:
    visited = {start}
    queue = deque([(start, [start])])

    while queue:
        position, path = queue.popleft()
        if position == target:
            return path

        for neighbour in get_neighbours(maze, position, blocked):
            if neighbour not in visited:
                visited.add(neighbour)
                queue.append((neighbour, path + [neighbour]))

    return []



def dfs(maze: list[list[int]], start: tuple[int, int], target: tuple[int, int], blocked: set[tuple[int, int]] | None = None) -> list[tuple[int, int]] | None:
    visited = {start}
    stack = [(start, [start])]

    while stack:
        position, path = stack.pop()

        if position == target:
            return path

        for neighbour in get_neighbours(maze, position, blocked):
            if neighbour not in visited:
                visited.add(neighbour)
                stack.append((neighbour, path + [neighbour]))

    return []


def h_manhattan_distance(p1: tuple[int, int], p2: tuple[int, int]) -> float:
    x1, y1 = p1
    x2, y2 = p2
    return abs(x1 - x2) + abs(y1 - y2)



def a_star(maze: list[list[int]], start: tuple[int, int], target: tuple[int, int], blocked: set[tuple[int, int]] | None = None) -> list[tuple[int, int]] | None:
    open_set = []
    heapq.heappush(open_set, (0, start, [start]))
    g_cost = {start: 0}
    closed_set = set()

    while open_set:
        _, current, path = heapq.heappop(open_set)
        if current == target:
            return path

        closed_set.add(current)

        for neighbour in get_neighbours(maze, current, blocked):
            tentative_g = g_cost[current] + 1
            if neighbour in closed_set:
                continue
            if neighbour not in g_cost or tentative_g < g_cost[neighbour]:
                g_cost[neighbour] = tentative_g
                f_cost = tentative_g + h_manhattan_distance(neighbour, target)
                heapq.heappush(open_set, (f_cost, neighbour, path + [neighbour]))

    return []