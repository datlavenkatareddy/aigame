import pygame
import heapq
import random

# Colors
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
GREEN = (0, 255, 0)
RED = (255, 0, 0)
BLUE = (0, 0, 255)

def get_neighbors(maze, pos):
    neighbors = []
    x, y = pos
    for dx, dy in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
        nx, ny = x + dx, y + dy
        if 0 <= nx < 10 and 0 <= ny < 10 and maze[nx][ny] == 0:
            neighbors.append((nx, ny))
    return neighbors

def astar(maze, start, end):
    def heuristic(a, b):
        return abs(a[0] - b[0]) + abs(a[1] - b[1])
    
    open_set = []
    heapq.heappush(open_set, (0, start))
    came_from = {}
    g_score = {start: 0}
    f_score = {start: heuristic(start, end)}
    
    while open_set:
        current = heapq.heappop(open_set)[1]
        if current == end:
            path = []
            while current in came_from:
                path.append(current)
                current = came_from[current]
            path.reverse()
            return path
        
        for neighbor in get_neighbors(maze, current):
            tentative_g = g_score[current] + 1
            if neighbor not in g_score or tentative_g < g_score[neighbor]:
                came_from[neighbor] = current
                g_score[neighbor] = tentative_g
                f_score[neighbor] = tentative_g + heuristic(neighbor, end)
                heapq.heappush(open_set, (f_score[neighbor], neighbor))
    
    return None

def generate_maze():
    maze = [[0 for _ in range(10)] for _ in range(10)]
    for i in range(10):
        for j in range(10):
            if (i, j) not in [(0, 0), (9, 9)] and random.random() < 0.3:
                maze[i][j] = 1
    path = astar(maze, (0, 0), (9, 9))
    if not path:
        return generate_maze()
    return maze

def draw_grid(screen, maze, player, goal, path=None):
    cell_size = 50
    for i in range(10):
        for j in range(10):
            color = WHITE if maze[i][j] == 0 else BLACK
            pygame.draw.rect(screen, color, (j * cell_size, i * cell_size, cell_size, cell_size))
    
    if path:
        for p in path:
            pygame.draw.rect(screen, BLUE, (p[1] * cell_size, p[0] * cell_size, cell_size, cell_size))
    
    pygame.draw.rect(screen, RED, (goal[1] * cell_size, goal[0] * cell_size, cell_size, cell_size))
    pygame.draw.rect(screen, GREEN, (player[1] * cell_size, player[0] * cell_size, cell_size, cell_size))

def main():
    pygame.init()
    screen = pygame.display.set_mode((500, 500))
    pygame.display.set_caption("AI Maze Solver Game")
    clock = pygame.time.Clock()
    
    maze = generate_maze()
    player = [0, 0]
    goal = (9, 9)
    path = None
    auto_path = None
    auto_index = 0
    
    running = True
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_r:
                    maze = generate_maze()
                    player = [0, 0]
                    path = None
                    auto_path = None
                    auto_index = 0
                elif event.key == pygame.K_SPACE:
                    path = astar(maze, tuple(player), goal)
                elif event.key == pygame.K_a:
                    if path:
                        auto_path = path[:]
                        auto_index = 0
                elif event.key in [pygame.K_UP, pygame.K_DOWN, pygame.K_LEFT, pygame.K_RIGHT]:
                    dx, dy = 0, 0
                    if event.key == pygame.K_UP:
                        dx = -1
                    elif event.key == pygame.K_DOWN:
                        dx = 1
                    elif event.key == pygame.K_LEFT:
                        dy = -1
                    elif event.key == pygame.K_RIGHT:
                        dy = 1
                    new_x = player[0] + dx
                    new_y = player[1] + dy
                    if 0 <= new_x < 10 and 0 <= new_y < 10 and maze[new_x][new_y] == 0:
                        player[0] = new_x
                        player[1] = new_y
        
        if auto_path and auto_index < len(auto_path):
            player[0], player[1] = auto_path[auto_index]
            auto_index += 1
            pygame.time.wait(200)
        
        if tuple(player) == goal:
            font = pygame.font.Font(None, 74)
            text = font.render("YOU WIN", True, (255, 255, 0))
            screen.blit(text, (150, 200))
            pygame.display.flip()
            pygame.time.wait(2000)
            running = False
        
        draw_grid(screen, maze, player, goal, path)
        pygame.display.flip()
        clock.tick(60)
    
    pygame.quit()

if __name__ == "__main__":
    main()