# 👾 Pac-Man AI

### A reinterpreted Pac-Man game featuring multiple AI agents that navigate the maze using classical search and adversarial algorithms.

Built with Python & Pygame

---

## 🎯 About the Project

This project is a **Pac-Man** game clone built with **Pygame** that features two game modes:

1. **Manual Mode** — The classic Pac-Man experience where the player controls Pac-Man using the keyboard.
2. **Autonomous Mode** — Pac-Man is controlled by an AI agent that uses one of three algorithms to play the game autonomously.

The project also exposes the **ghost pathfinding algorithm** as a configurable option, allowing the user to observe how DFS, BFS, and A* fare at chasing Pac-Man. The project demonstrates key AI concepts such as **reflex agents**, **minimax game trees**, **alpha-beta pruning**, **graph search**, and **heuristic evaluation functions**.

---

## ✨ Features

| Feature | Description |
|---|---|
| 🎮 **Manual Play Mode** | Classic Pac-Man gameplay with arrow key controls |
| 🤖 **Autonomous Mode** | Watch Pac-Man play itself using a chosen AI algorithm |
| 🧠 **Reflex Agent** | Rule-based agent that reacts to the immediate game state |
| ♟️ **Minimax Agent** | Adversarial search agent that plans ahead against ghost moves |
| ✂️ **Alpha-Beta Agent** | Minimax with pruning for faster, deeper search |
| 👻 **Ghost AI** | Four unique ghosts (Blinky, Pinky, Inky, Clyde) with targeting logic |
| 🗺️ **Switchable Ghost Pathfinding** | Ghost chase paths computed via DFS, BFS, or A* — switchable at runtime |
| 🟡 **Power Pellets** | Eating a power pellet turns ghosts frightened |
| 🍒 **Fruit Bonuses** | Cherry spawns at pellet thresholds for bonus points |
| 👁️ **Debug Path Overlay** | Press **P** during gameplay to visualize ghost chase paths |
| 🏆 **Scoring System** | Pellets, power pellets, ghost captures, and fruit rewards |

---

## 🧠 How the AI Works

### Pac-Man AI Agents

There are three AI agents available for controlling Pac-Man, all implemented in `ai_alg.py`.

#### 1. 🔵 Reflex Agent

A reactive, rule-based agent that makes decisions based solely on the current game state — no lookahead.

**Priority order:**
1. **Chase frightened ghosts** — If any ghost is frightened, BFS-navigate directly to the nearest one.
2. **Evade dangerous ghosts** — If a non-frightened ghost is within 8 tiles, move to maximise Manhattan distance from it.
3. **Collect the nearest pellet** — BFS-navigate to the closest remaining pellet.

#### 2. ♟️ Minimax Agent

The Minimax algorithm treats the game as an adversarial search problem, in which Pac-Man competes against ghosts. Pac-Man tries to maximize its score, while ghosts act as adversaries trying to minimize it, by forcing Pac-Man into losing situations.

Minimax Agent is an adversarial search agent that models the game as a two-player zero-sum game: Pac-Man (maximiser) vs. all ghosts (minimisers).

* **Search depth:** 6 half-plies (alternating Pac-Man and ghost turns)
* **Ghost modelling:** Ghosts greedily move toward Pac-Man when not frightened, and away from Pac-Man when frightened
* **Evaluation Function:**
  - `+points` for pellets already eaten
  - `−penalty` for distance to the nearest remaining pellet
  - `−heavy penalty` if a non-frightened ghost is within 4 tiles
  - `+bonus` for proximity to frightened ghosts
  - Returns `-99999` if Pac-Man occupies the same tile as a non-frightened ghost (terminal loss)

#### 3. ✂️ Alpha-Beta Agent

Identical to Minimax but enhanced with **alpha-beta pruning**, which cuts off branches that cannot possibly influence the final decision. This allows the agent to search the same depth more efficiently, or explore deeper within the same time budget.

* **Alpha (α):** best value Pac-Man can guarantee so far
* **Beta (β):** best value the ghosts can guarantee so far
* A branch is pruned when `β ≤ α`

---

### Ghost AI

Each ghost has a unique personality implemented through its **chase target** logic:

| Ghost | Colour | Targeting Strategy |
|---|---|---|
| 🔴 **Blinky** | Red | Directly targets Pac-Man's current tile |
| 🩷 **Pinky** | Pink | Targets 4 tiles *ahead* of Pac-Man's current direction |
| 🩵 **Inky** | Blue | Uses a vector from Blinky to a point 2 tiles ahead of Pac-Man, then doubles it |
| 🟠 **Clyde** | Orange | Chases Pac-Man if more than 8 tiles away; retreats to scatter corner otherwise |

Ghosts alternate between **Scatter mode** (patrol their corner) and **Chase mode** (use targeting logic), cycling on a 7 s / 20 s timer. When a power pellet is eaten, all ghosts enter **Frightened mode** and move away from Pac-Man for 8 seconds at half speed.

#### Ghost Pathfinding Algorithms (switchable in the UI)

| Algorithm | Description |
|---|---|
| **DFS** | Depth-First Search — fast but may produce suboptimal paths |
| **BFS** | Breadth-First Search — guarantees the shortest path |
| **A\*** | A-Star with Manhattan distance heuristic — optimal and efficient |

---

## 📁 Project Structure

```
pac-man-ai-team23/
│
├── main.py           # Entry point — game loop, event handling, rendering orchestration
├── pacman.py         # Pacman class — movement, pellet eating, AI integration
├── ghosts.py         # Ghost base class + Blinky, Pinky, Inky, Clyde subclasses
├── ai_alg.py         # All Pac-Man AI algorithms: Reflex, Minimax, Alpha-Beta
├── search.py         # Graph search algorithms: BFS, DFS, A* (used by ghosts)
├── entity.py         # Base Entity class — tile-based movement, collision helpers
├── maze.py           # Maze grid definition and reset logic
├── grid.py           # Maze renderer (draws walls, pellets, power pellets)
├── Pellets.py        # Pellet sprite drawing helpers
├── fruit.py          # Fruit (cherry) class — spawning, collision, scoring
├── animation.py      # Sprite animation helper
├── sprites.py        # Spritesheet loader for Pac-Man and ghost sprites
├── modes.py          # Ghost mode timer definitions (SCATTER / CHASE durations)
├── ui.py             # In-game UI panel — mode, ghost path, and AI algorithm buttons
├── utils.py          # Global constants (screen size, tile size, direction vectors, colours)
├── spritesheet.png         # Pac-Man sprite 
└── spritesheet_mspacman.png  # Ms. Pac-Man sprite 
```

---

## 🚀 Getting Started

### Prerequisites

* **Python 3.10+**
* **Pygame** — game development library for Python

### Installation

```bash
pip install pygame
```

### Running the Game

```bash
python main.py
```

---

## 🎮 Game Controls

### Before the Game Starts

| Action | Control |
|---|---|
| Start game | Press **Space** |
| Select mode (Manual / Auto) | Click **AUTO** or **MANUAL** button in the side panel |
| Select ghost path algorithm | Click **DFS**, **BFS**, or **A\*** button in the side panel |
| Select Pac-Man AI algorithm | Click **REFLEX**, **MINIMAX**, or **ALPHA-BETA** button |

### During Gameplay (Manual Mode)

| Action | Control |
|---|---|
| Move Pac-Man | **Arrow Keys** (↑ ↓ ← →) |
| Toggle ghost path overlay | **P** |

### Game Over

| Action | Control |
|---|---|
| Restart | Press **R** |

### Autonomous Mode

In Auto mode, the selected AI agent controls Pac-Man automatically. The side panel allows you to switch both the **Pac-Man AI** and the **Ghost pathfinding algorithm** before starting the game. Use the ghost **path** (press **P**) to visualise how each ghost algorithm chases Pac-Man in real time.

---

## 📊 Scoring

| Event | Points |
|---|---|
| Regular pellet | +10 |
| Power pellet | +50 |
| Eating a frightened ghost | +200 |
| Eating a cherry | +100 |
| Caught by a ghost (with lives remaining) | −500 |

---

## 👥 Team

| Name | GitHub |
|---|---|
| Alex Tat | [@alex91tat](https://github.com/alex91tat) |
| Ariana Turc | [@arianaturc](https://github.com/arianaturc) |
| Paul Dobra | [@pold8](https://github.com/pold8) |

---

<div align="center">


</div>
