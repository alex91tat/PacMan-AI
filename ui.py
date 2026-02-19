import pygame

class Button:
    def __init__(self, x, y, w, h, text, group=None):
        self.rect = pygame.Rect(x, y, w, h)
        self.text = text
        self.group = group
        self.active = False

    def draw(self, screen, font):
        if self.active:
            color = (180, 60, 140)
        else:
            color = (80, 80, 80)

        pygame.draw.rect(screen, color, self.rect, border_radius=10)

        label = font.render(self.text, True, (255, 255, 255))
        screen.blit(label, label.get_rect(center=self.rect.center))

    def click(self, pos):
        return self.rect.collidepoint(pos)

class UI:
    def __init__(self, window_width=1150, maze_width=900):
        self.window_width = window_width
        self.maze_width = maze_width

        self.font = pygame.font.SysFont("arial", 26, bold=True)

        bx = maze_width + 30
        bw = 180
        bh = 50
        gap = 15

        self.buttons = []

        self.mode_buttons = [
            Button(bx, 100, bw, bh, "AUTO", group="mode"),
            Button(bx, 100 + (bh + gap), bw, bh, "MANUAL", group="mode")
        ]

        self.path_buttons = [
            Button(bx, 100 + 3*(bh + gap), bw, bh, "DFS", group="path"),
            Button(bx, 100 + 4*(bh + gap), bw, bh, "BFS", group="path"),
            Button(bx, 100 + 5*(bh + gap), bw, bh, "A*", group="path")
        ]

        self.ai_buttons = [
            Button(bx, 100 + 7*(bh + gap), bw, bh, "REFLEX", group="ai"),
            Button(bx, 100 + 8*(bh + gap), bw, bh, "MINIMAX", group="ai"),
            Button(bx, 100 + 9*(bh + gap), bw, bh, "ALPHA-BETA", group="ai")
        ]

        self.buttons += self.mode_buttons
        self.buttons += self.path_buttons
        self.buttons += self.ai_buttons

        self.mode_selection = "MANUAL"
        self.path_selection = "dfs"
        self.ai_selection = "reflex"

        self._activate_default()

    def _activate_default(self):
        for b in self.mode_buttons:
            b.active = (b.text == "MANUAL")
        for b in self.path_buttons:
            b.active = (b.text == "DFS")
        for b in self.ai_buttons:
            b.active = (b.text == "REFLEX")

    def _update_group(self, group, selected_text):
        for b in group:
            b.active = (b.text == selected_text)

    def update(self, event):
        if event.type != pygame.MOUSEBUTTONDOWN:
            return

        mx, my = pygame.mouse.get_pos()

        for b in self.buttons:
            if b.click((mx, my)):

                if b.group == "mode":
                    self.mode_selection = b.text
                    self._update_group(self.mode_buttons, b.text)

                elif b.group == "path":
                    if b.text == "DFS":
                        self.path_selection = "dfs"
                    elif b.text == "BFS":
                        self.path_selection = "bfs"
                    elif b.text == "A*":
                        self.path_selection = "a_star"

                    self._update_group(self.path_buttons, b.text)

                elif b.group == "ai":
                    if b.text == "REFLEX":
                        self.ai_selection = "reflex"
                    elif b.text == "MINIMAX":
                        self.ai_selection = "minimax"
                    elif b.text == "ALPHA-BETA":
                        self.ai_selection = "alpha_beta"

                    self._update_group(self.ai_buttons, b.text)

    def draw(self, screen):
        for b in self.buttons:
            b.draw(screen, self.font)
