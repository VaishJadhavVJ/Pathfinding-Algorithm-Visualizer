import pygame
from collections import deque
from queue import PriorityQueue


pygame.init()
pygame.font.init()


WIDTH = 800
HEIGHT = 900
GRID_HEIGHT = 800
INFO_PANEL_HEIGHT = 100
WIN = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Pathfinding Visualizer (A*, Dijkstra, BFS)")


WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
GREY = (128, 128, 128)
ORANGE = (255, 165, 0)
TURQUOISE = (64, 224, 208)
MUD = (160, 82, 45)
BLUE = (0, 0, 255)


GREEN = (0, 255, 0)
RED = (255, 0, 0)
PURPLE = (128, 0, 128)


INSTRUCTION_FONT = pygame.font.SysFont('Arial', 18)


class Node:
    def __init__(self, row, col, width, total_rows):
        self.row = row
        self.col = col
        self.x = col * width
        self.y = row * width + INFO_PANEL_HEIGHT
        self.color = WHITE
        self.width = width
        self.total_rows = total_rows
        self.neighbors = []
        self.weight = 1

    def get_pos(self):
        return self.row, self.col


    def is_start(self): return self.color == ORANGE
    def is_end(self): return self.color == TURQUOISE
    def is_wall(self): return self.color == BLACK
    def is_open(self): return self.color == GREEN
    def is_visited(self): return self.color == RED
    def is_mud(self): return self.color == MUD


    def reset(self):
        self.color = WHITE
        self.weight = 1

    def make_start(self): self.color = ORANGE
    def make_end(self): self.color = TURQUOISE
    def make_wall(self): self.color = BLACK
    def make_open(self): self.color = GREEN
    def make_visited(self): self.color = RED
    def make_path(self): self.color = PURPLE

    def make_mud(self):
        self.color = MUD
        self.weight = 5

    def draw(self, win):
        pygame.draw.rect(win, self.color, (self.x, self.y, self.width, self.width))

    def update_neighbors(self, grid):
        self.neighbors = []
        if self.row < self.total_rows - 1 and not grid[self.row + 1][self.col].is_wall(): # DOWN
            self.neighbors.append(grid[self.row + 1][self.col])
        if self.row > 0 and not grid[self.row - 1][self.col].is_wall(): # UP
            self.neighbors.append(grid[self.row - 1][self.col])
        if self.col < self.total_rows - 1 and not grid[self.row][self.col + 1].is_wall(): # RIGHT
            self.neighbors.append(grid[self.row][self.col + 1])
        if self.col > 0 and not grid[self.row][self.col - 1].is_wall(): # LEFT
            self.neighbors.append(grid[self.row][self.col - 1])


def h(p1, p2):
    x1, y1 = p1
    x2, y2 = p2
    return abs(x1 - x2) + abs(y1 - y2)


def a_star_algorithm(draw_func, grid, start, end):
    count = 0
    pq = PriorityQueue()
    start_h_score = h(start.get_pos(), end.get_pos())
    pq.put((start_h_score, count, start))
    came_from = {}
    g_score = {node: float("inf") for row in grid for node in row}
    g_score[start] = 0
    f_score = {node: float("inf") for row in grid for node in row}
    f_score[start] = start_h_score
    pq_hash = {start}

    while not pq.empty():
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                return False
        current = pq.get()[2]
        pq_hash.remove(current)
        if current == end:
            reconstruct_path(came_from, end, draw_func)
            end.make_end(); start.make_start(); return True
        for neighbor in current.neighbors:
            temp_g_score = g_score[current] + neighbor.weight
            if temp_g_score < g_score[neighbor]:
                came_from[neighbor] = current
                g_score[neighbor] = temp_g_score
                f_score[neighbor] = temp_g_score + h(neighbor.get_pos(), end.get_pos())
                if neighbor not in pq_hash:
                    count += 1
                    pq.put((f_score[neighbor], count, neighbor))
                    pq_hash.add(neighbor)
                    neighbor.make_open()
        draw_func()
        if current != start: current.make_visited()
    return False

def dijkstra_algorithm(draw_func, grid, start, end):
    count = 0
    pq = PriorityQueue()
    pq.put((0, count, start))
    came_from = {}
    g_score = {node: float("inf") for row in grid for node in row}
    g_score[start] = 0
    pq_hash = {start}

    while not pq.empty():
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                return False
        current = pq.get()[2]
        pq_hash.remove(current)
        if current == end:
            reconstruct_path(came_from, end, draw_func)
            end.make_end(); start.make_start(); return True
        for neighbor in current.neighbors:
            temp_g_score = g_score[current] + neighbor.weight
            if temp_g_score < g_score[neighbor]:
                came_from[neighbor] = current
                g_score[neighbor] = temp_g_score
                if neighbor not in pq_hash:
                    count += 1
                    pq.put((g_score[neighbor], count, neighbor))
                    pq_hash.add(neighbor)
                    neighbor.make_open()
        draw_func()
        if current != start: current.make_visited()
    return False

def bfs_algorithm(draw_func, grid, start, end):
    queue = deque([start])
    came_from = {}
    visited = {start}
    while queue:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                return False
        current = queue.popleft()
        if current == end:
            reconstruct_path(came_from, end, draw_func)
            end.make_end(); start.make_start(); return True
        for neighbor in current.neighbors:
            if neighbor not in visited:
                visited.add(neighbor); came_from[neighbor] = current
                queue.append(neighbor); neighbor.make_open()
        draw_func()
        if current != start: current.make_visited()
    return False


def reconstruct_path(came_from, current, draw_func):
    while current in came_from:
        current = came_from[current]
        if current.is_start():
            break
        current.make_path()
        draw_func()


def make_grid(rows, width):
    grid = []
    gap = width // rows
    for i in range(rows):
        grid.append([])
        for j in range(rows):
            node = Node(i, j, gap, rows)
            grid[i].append(node)
    return grid

def draw_grid_lines(win, rows, width):
    gap = width // rows
    for i in range(rows):
        pygame.draw.line(win, GREY, (0, i * gap + INFO_PANEL_HEIGHT), (width, i * gap + INFO_PANEL_HEIGHT))
        for j in range(rows):
            pygame.draw.line(win, GREY, (j * gap, INFO_PANEL_HEIGHT), (j * gap, width + INFO_PANEL_HEIGHT))


def draw_instructions(win, width):
    pygame.draw.line(win, BLACK, (0, INFO_PANEL_HEIGHT - 2), (width, INFO_PANEL_HEIGHT - 2), 2)


    text1 = INSTRUCTION_FONT.render("A: Run A* Search", 1, BLUE)
    text2 = INSTRUCTION_FONT.render("D: Run Dijkstra's", 1, BLUE)
    text3 = INSTRUCTION_FONT.render("SPACE: Run BFS", 1, BLUE)
    text4 = INSTRUCTION_FONT.render("Left Click: Draw (Start, End, Wall)", 1, BLUE)
    text5 = INSTRUCTION_FONT.render("Middle Click: Draw Weight (Mud)", 1, BLUE)
    text6 = INSTRUCTION_FONT.render("Right Click: Erase", 1, BLUE)
    text7 = INSTRUCTION_FONT.render("C: Clear Board", 1, BLUE)
    win.blit(text1, (10, 10))
    win.blit(text2, (10, 35))
    win.blit(text3, (10, 60))
    win.blit(text4, (250, 10))
    win.blit(text5, (250, 35))
    win.blit(text6, (250, 60))
    win.blit(text7, (650, 10))

def draw(win, grid, rows, width, height):
    win.fill(WHITE)

    for row in grid:
        for node in row:
            node.draw(win)
    draw_grid_lines(win, rows, width)
    draw_instructions(win, width)

    pygame.display.update()
def get_clicked_pos(pos, rows, width):
    gap = width // rows
    x, y = pos
    if y < INFO_PANEL_HEIGHT:
        return -1, -1
    y = y - INFO_PANEL_HEIGHT

    row = y // gap
    col = x // gap

    return int(row), int(col)

def main(win, width, height):
    ROWS = 50
    grid = make_grid(ROWS, width)

    start_node = None
    end_node = None

    running = True

    while running:
        draw(win, grid, ROWS, width, height)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

            mouse_buttons = pygame.mouse.get_pressed()
            pos = pygame.mouse.get_pos()
            row, col = get_clicked_pos(pos, ROWS, width)
            if not (0 <= row < ROWS and 0 <= col < ROWS):
                continue

            node = grid[row][col]

            if mouse_buttons[0]:
                if not start_node and node != end_node and not node.is_mud():
                    start_node = node
                    start_node.make_start()
                elif not end_node and node != start_node and not node.is_mud():
                    end_node = node
                    end_node.make_end()
                elif node != end_node and node != start_node:
                    node.make_wall()

            elif mouse_buttons[1]:
                if node != start_node and node != end_node:
                    node.make_mud()

            elif mouse_buttons[2]:
                node.reset()
                if node == start_node: start_node = None
                elif node == end_node: end_node = None
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_a and start_node and end_node:
                    for row in grid:
                        for node in row: node.update_neighbors(grid)
                    a_star_algorithm(lambda: draw(win, grid, ROWS, width, height), grid, start_node, end_node)

                if event.key == pygame.K_d and start_node and end_node:
                    for row in grid:
                        for node in row: node.update_neighbors(grid)
                    dijkstra_algorithm(lambda: draw(win, grid, ROWS, width, height), grid, start_node, end_node)

                if event.key == pygame.K_SPACE and start_node and end_node:
                    for row in grid:
                        for node in row: node.update_neighbors(grid)
                    bfs_algorithm(lambda: draw(win, grid, ROWS, width, height), grid, start_node, end_node)

                if event.key == pygame.K_c:
                    start_node = None
                    end_node = None
                    grid = make_grid(ROWS, width)

    pygame.quit()
if __name__ == "__main__":
    main(WIN, WIDTH, HEIGHT)