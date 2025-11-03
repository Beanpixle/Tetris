
import pygame
import random

# Initialize pygame
pygame.init()

# Screen dimensions
SCREEN_WIDTH = 300
SCREEN_HEIGHT = 600
GRID_SIZE = 30
GRID_WIDTH = SCREEN_WIDTH // GRID_SIZE
GRID_HEIGHT = SCREEN_HEIGHT // GRID_SIZE

# Colors
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
RED = (255, 0, 0)
GREEN = (0, 255, 0)
BLUE = (0, 0, 255)
CYAN = (0, 255, 255)
MAGENTA = (255, 0, 255)
YELLOW = (255, 255, 0)
ORANGE = (255, 165, 0)

# Tetromino shapes
SHAPES = [
    [[1, 1, 1, 1]],
    [[1, 1], [1, 1]],
    [[0, 1, 1], [1, 1, 0]],
    [[1, 1, 0], [0, 1, 1]],
    [[1, 1, 1], [0, 1, 0]],
    [[1, 1, 1], [1, 0, 0]],
    [[1, 1, 1], [0, 0, 1]]
]

COLORS = [CYAN, YELLOW, MAGENTA, GREEN, RED, ORANGE, BLUE]

class Tetromino:
    def __init__(self, shape, color):
        self.shape = shape
        self.color = color
        self.x = GRID_WIDTH // 2 - len(shape[0]) // 2
        self.y = 0

    def rotate(self):
        self.shape = [list(row) for row in zip(*self.shape[::-1])]

def create_grid(locked_positions):
    grid = [[BLACK for _ in range(GRID_WIDTH)] for _ in range(GRID_HEIGHT)]
    for y in range(GRID_HEIGHT):
        for x in range(GRID_WIDTH):
            if (x, y) in locked_positions:
                grid[y][x] = locked_positions[(x, y)]
    return grid

def draw_grid(surface, grid):
    for y in range(GRID_HEIGHT):
        for x in range(GRID_WIDTH):
            pygame.draw.rect(surface, grid[y][x], (x * GRID_SIZE, y * GRID_SIZE, GRID_SIZE, GRID_SIZE), 0)
    for x in range(GRID_WIDTH):
        pygame.draw.line(surface, WHITE, (x * GRID_SIZE, 0), (x * GRID_SIZE, SCREEN_HEIGHT))
    for y in range(GRID_HEIGHT):
        pygame.draw.line(surface, WHITE, (0, y * GRID_SIZE), (SCREEN_WIDTH, y * GRID_SIZE))

def valid_space(tetromino, grid):
    for y, row in enumerate(tetromino.shape):
        for x, cell in enumerate(row):
            if cell:
                if (tetromino.x + x < 0 or tetromino.x + x >= GRID_WIDTH or
                    tetromino.y + y >= GRID_HEIGHT or
                    grid[tetromino.y + y][tetromino.x + x] != BLACK):
                    return False
    return True

def clear_rows(grid, locked_positions):
    cleared_rows = 0
    for y in range(GRID_HEIGHT - 1, -1, -1):
        if BLACK not in grid[y]:
            cleared_rows += 1
            for x in range(GRID_WIDTH):
                del locked_positions[(x, y)]
            for key in sorted(locked_positions, key=lambda k: k[1], reverse=True):
                if key[1] < y:
                    locked_positions[(key[0], key[1] + 1)] = locked_positions.pop(key)
    return cleared_rows

def draw_next_tetromino(surface, tetromino):
    font = pygame.font.SysFont("comicsans", 24)
    label = font.render("Next Shape", 1, WHITE)
    surface.blit(label, (SCREEN_WIDTH + 10, 10))
    for y, row in enumerate(tetromino.shape):
        for x, cell in enumerate(row):
            if cell:
                pygame.draw.rect(surface, tetromino.color, (SCREEN_WIDTH + 10 + x * GRID_SIZE, 50 + y * GRID_SIZE, GRID_SIZE, GRID_SIZE), 0)

def main():
    screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
    clock = pygame.time.Clock()
    locked_positions = {}
    grid = create_grid(locked_positions)

    current_tetromino = Tetromino(random.choice(SHAPES), random.choice(COLORS))
    next_tetromino = Tetromino(random.choice(SHAPES), random.choice(COLORS))
    change_tetromino = False
    fall_time = 0
    score = 0

    running = True
    while running:
        grid = create_grid(locked_positions)
        fall_time += clock.get_rawtime()
        clock.tick()

        if fall_time / 1000 > 0.5:
            fall_time = 0
            current_tetromino.y += 1
            if not valid_space(current_tetromino, grid) and current_tetromino.y > 0:
                current_tetromino.y -= 1
                change_tetromino = True

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_LEFT:
                    current_tetromino.x -= 1
                    if not valid_space(current_tetromino, grid):
                        current_tetromino.x += 1
                if event.key == pygame.K_RIGHT:
                    current_tetromino.x += 1
                    if not valid_space(current_tetromino, grid):
                        current_tetromino.x -= 1
                if event.key == pygame.K_DOWN:
                    current_tetromino.y += 1
                    if not valid_space(current_tetromino, grid):
                        current_tetromino.y -= 1
                if event.key == pygame.K_UP:
                    current_tetromino.rotate()
                    if not valid_space(current_tetromino, grid):
                        current_tetromino.rotate()
                        current_tetromino.rotate()
                        current_tetromino.rotate()

        shape_pos = [(current_tetromino.x + x, current_tetromino.y + y)
                     for y, row in enumerate(current_tetromino.shape) for x, cell in enumerate(row) if cell]

        for pos in shape_pos:
            x, y = pos
            if y >= 0:
                grid[y][x] = current_tetromino.color

        if change_tetromino:
            for pos in shape_pos:
                locked_positions[(pos[0], pos[1])] = current_tetromino.color
            current_tetromino = next_tetromino
            next_tetromino = Tetromino(random.choice(SHAPES), random.choice(COLORS))
            change_tetromino = False
            score += clear_rows(grid, locked_positions) * 10

        screen.fill(BLACK)
        draw_grid(screen, grid)
        pygame.display.update()

    pygame.quit()

main()
