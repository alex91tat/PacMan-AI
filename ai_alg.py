import math
from collections import deque
from maze import maze
from search import get_neighbours
from utils import UP, DOWN, LEFT, RIGHT, STOP


DIRECTIONS = [UP, DOWN, LEFT, RIGHT]


def direction_to_delta(direction):
    if direction == UP: return (-1, 0)
    if direction == DOWN: return (1, 0)
    if direction == LEFT: return (0, -1)
    if direction == RIGHT: return (0, 1)
    return (0, 0)


def apply_move(rc, direction):
    dr, dc = direction_to_delta(direction)
    return (rc[0] + dr, rc[1] + dc)


def is_walkable(rc):
    r, c = rc
    return (
        0 <= r < len(maze)
        and 0 <= c < len(maze[0])
        and maze[r][c] not in {3, 4, 5, 6, 7, 8, 9}
    )


def legal_moves(rc):
    return [d for d in DIRECTIONS if is_walkable(apply_move(rc, d))]

def bfs_path(start_rc, goal_rc):
    if start_rc == goal_rc:
        return [start_rc]

    q = deque([start_rc])
    parents = {start_rc: None}

    while q:
        cur = q.popleft()
        if cur == goal_rc:
            break

        for nr, nc in get_neighbours(maze, cur):
            nxt = (nr, nc)
            if nxt not in parents:
                parents[nxt] = cur
                q.append(nxt)

    if goal_rc not in parents:
        return []

    path = []
    cur = goal_rc
    while cur:
        path.append(cur)
        cur = parents[cur]

    path.reverse()
    return path


def find_nearest_pellet(start_rc):
    q = deque([start_rc])
    visited = {start_rc}

    while q:
        rc = q.popleft()
        r, c = rc
        if maze[r][c] in (1, 2):
            return rc

        for nr, nc in get_neighbours(maze, rc):
            if (nr, nc) not in visited:
                visited.add((nr, nc))
                q.append((nr, nc))

    return None

def nearest_pellet_distance(rc):
    q = deque([(rc, 0)])
    visited = {rc}

    while q:
        (vr, vc), dist = q.popleft()
        if maze[vr][vc] in (1, 2):
            return dist
        for nr, nc in get_neighbours(maze, (vr, vc)):
            nxt = (nr, nc)
            if nxt not in visited:
                visited.add(nxt)
                q.append((nxt, dist + 1))

    return 20


def evaluate_state(pac_rc, ghosts, pellets_left):
    score = 0

    score += (4000 - pellets_left * 8)

    d = nearest_pellet_distance(pac_rc)
    score -= d * 5

    for gpos, frightened in ghosts:
        gx, gy = gpos
        dist = abs(gx - pac_rc[0]) + abs(gy - pac_rc[1])

        if not frightened:
            if dist == 0:
                return -99999
            if dist < 4:
                score -= (5 - dist) * 150

        else:
            score += max(0, 10 - dist) * 50

    return score

def reflex_action(game_state):
    pac_rc = game_state["pac_rc"]
    ghost_states = game_state["ghost_states"]
    pellets_left = game_state["pellets_left"]

    frightened_ghosts = [
        gpos for (gpos, fr) in ghost_states if fr
    ]

    if frightened_ghosts:
        nearest = None
        best_dist = 999

        for (gx, gy) in frightened_ghosts:
            d = abs(gx - pac_rc[0]) + abs(gy - pac_rc[1])
            if d < best_dist:
                best_dist = d
                nearest = (gx, gy)

        path = bfs_path(pac_rc, nearest)
        if len(path) > 1:
            nxt = path[1]
            for d in DIRECTIONS:
                if apply_move(pac_rc, d) == nxt:
                    return d

    dangerous = []
    for gpos, fr in ghost_states:
        if not fr:
            d = abs(gpos[0] - pac_rc[0]) + abs(gpos[1] - pac_rc[1])
            if d <= 8:
                dangerous.append((gpos, d))

    if dangerous:
        closest = min(dangerous, key=lambda x: x[1])[0]

        best_move = STOP
        best_dist = -9999

        for d in legal_moves(pac_rc):
            nxt = apply_move(pac_rc, d)
            dist = abs(nxt[0] - closest[0]) + abs(nxt[1] - closest[1])
            if dist > best_dist:
                best_dist = dist
                best_move = d

        if best_move != STOP:
            return best_move

    pellet_rc = find_nearest_pellet(pac_rc)
    if pellet_rc:
        path = bfs_path(pac_rc, pellet_rc)
        if len(path) > 1:
            nxt = path[1]
            for d in DIRECTIONS:
                if apply_move(pac_rc, d) == nxt:
                    return d

    moves = legal_moves(pac_rc)
    return moves[0] if moves else STOP

def minimax_action(game_state, depth=6):
    pac_start = game_state["pac_rc"]
    ghosts = game_state["ghost_states"]
    pellets_left = game_state["pellets_left"]

    def pac_turn(pac_rc, ghosts, depth):
        if depth == 0:
            return evaluate_state(pac_rc, ghosts, pellets_left), STOP

        best_score = -999999
        best_move = STOP

        for d in legal_moves(pac_rc):
            nxt = apply_move(pac_rc, d)
            score = ghost_turn(nxt, ghosts, depth)
            if score > best_score:
                best_score = score
                best_move = d

        return best_score, best_move

    def ghost_turn(pac_rc, ghosts, depth):
        new_states = []

        for (gpos, frightened) in ghosts:
            gx, gy = gpos

            if frightened:
                possible = get_neighbours(maze, (gx, gy))
                if not possible:
                    new_states.append((gpos, frightened))
                    continue

                bestp = None
                bestd = -1
                for nx, ny in possible:
                    d = abs(nx - pac_rc[0]) + abs(ny - pac_rc[1])
                    if d > bestd:
                        bestd = d
                        bestp = (nx, ny)

                new_states.append((bestp, frightened))

            else:
                possible = get_neighbours(maze, (gx, gy))
                if not possible:
                    new_states.append((gpos, frightened))
                    continue

                bestp = None
                bestd = 9999
                for nx, ny in possible:
                    d = abs(nx - pac_rc[0]) + abs(ny - pac_rc[1])
                    if d < bestd:
                        bestd = d
                        bestp = (nx, ny)

                new_states.append((bestp, frightened))

        score, _ = pac_turn(pac_rc, new_states, depth - 1)
        return score

    _, move = pac_turn(pac_start, ghosts, depth)
    return move if move != STOP else (legal_moves(pac_start) or [STOP])[0]

def alphabeta_action(game_state, depth=6):
    pac_start = game_state["pac_rc"]
    ghosts = game_state["ghost_states"]
    pellets_left = game_state["pellets_left"]

    def pac_turn(pac_rc, ghosts, depth, alpha, beta):
        if depth == 0:
            return evaluate_state(pac_rc, ghosts, pellets_left), STOP

        best_score = -999999
        best_move = STOP

        for d in legal_moves(pac_rc):
            nxt = apply_move(pac_rc, d)
            score = ghost_turn(nxt, ghosts, depth, alpha, beta)

            if score > best_score:
                best_score = score
                best_move = d

            alpha = max(alpha, best_score)
            if beta <= alpha:
                break

        return best_score, best_move

    def ghost_turn(pac_rc, ghosts, depth, alpha, beta):
        new_states = []

        for (gpos, frightened) in ghosts:
            gx, gy = gpos
            possible = get_neighbours(maze, (gx, gy))

            if not possible:
                new_states.append((gpos, frightened))
                continue

            if frightened:
                bestp = max(possible, key=lambda p: abs(p[0] - pac_rc[0]) + abs(p[1] - pac_rc[1]))
            else:
                bestp = min(possible, key=lambda p: abs(p[0] - pac_rc[0]) + abs(p[1] - pac_rc[1]))

            new_states.append((bestp, frightened))

        score, _ = pac_turn(pac_rc, new_states, depth - 1, alpha, beta)
        return score

    _, mv = pac_turn(pac_start, ghosts, depth, -99999, 99999)
    return mv if mv != STOP else (legal_moves(pac_start) or [STOP])[0]

class PacmanAI:
    def __init__(self, algorithm="reflex"):
        self.algorithm = algorithm

    def set_algorithm(self, a):
        self.algorithm = a

    def compute_action(self, state):
        if self.algorithm == "reflex":
            return reflex_action(state)
        if self.algorithm == "minimax":
            return minimax_action(state)
        if self.algorithm == "alpha_beta":
            return alphabeta_action(state)
        return STOP
