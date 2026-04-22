import pygame
import heapq
import random
import math

# --- Neon Colors ---
BG_COLOR = (10, 10, 20)
WALL_COLOR = (0, 0, 0) # Base wall
GRID_COLOR = (20, 20, 40)
NEON_CYAN = (0, 255, 255)
NEON_PINK = (255, 20, 147)
NEON_GREEN = (57, 255, 20)
NEON_PURPLE = (153, 50, 204)

def get_neighbors(maze, pos, width, height):
    neighbors = []
    x, y = pos
    for dx, dy in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
        nx, ny = x + dx, y + dy
        if 0 <= nx < width and 0 <= ny < height and maze[nx][ny] == 0:
            neighbors.append((nx, ny))
    return neighbors

def astar(maze, start, end, width, height):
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
        
        for neighbor in get_neighbors(maze, current, width, height):
            tentative_g = g_score[current] + 1
            if neighbor not in g_score or tentative_g < g_score[neighbor]:
                came_from[neighbor] = current
                g_score[neighbor] = tentative_g
                f_score[neighbor] = tentative_g + heuristic(neighbor, end)
                heapq.heappush(open_set, (f_score[neighbor], neighbor))
    
    return None

def generate_maze(width, height):
    # DFS maze generation for better structure instead of random noise
    maze = [[1 for _ in range(height)] for _ in range(width)]
    
    def carve_passages_from(cx, cy):
        directions = [(0, -2), (0, 2), (-2, 0), (2, 0)]
        random.shuffle(directions)
        
        for dx, dy in directions:
            nx, ny = cx + dx, cy + dy
            if 0 <= nx < width and 0 <= ny < height and maze[nx][ny] == 1:
                maze[cx + dx//2][cy + dy//2] = 0
                maze[nx][ny] = 0
                carve_passages_from(nx, ny)
                
    maze[0][0] = 0
    carve_passages_from(0, 0)
    
    # Ensure goal is reachable and clear
    maze[width-1][height-1] = 0
    
    return maze

def draw_glow_rect(surface, color, rect, border_radius=0, glow_radius=10):
    # Draw base rect
    pygame.draw.rect(surface, color, rect, border_radius=border_radius)
    # Simple glow by drawing slightly larger rects with lower alpha
    alpha = 50
    for i in range(1, glow_radius):
        # We need a surface with SRCALPHA for transparency
        glow_surf = pygame.Surface((rect[2] + i*2, rect[3] + i*2), pygame.SRCALPHA)
        pygame.draw.rect(glow_surf, (*color, alpha // i), glow_surf.get_rect(), border_radius=border_radius)
        surface.blit(glow_surf, (rect[0] - i, rect[1] - i))

class Particle:
    def __init__(self, x, y, color):
        self.x = x
        self.y = y
        self.vx = random.uniform(-1, 1)
        self.vy = random.uniform(-1, 1)
        self.life = 255
        self.color = color

    def update(self):
        self.x += self.vx
        self.y += self.vy
        self.life -= 10

    def draw(self, surface):
        if self.life > 0:
            # Pygame can't draw circles with alpha directly, so we create a surface
            radius = 3
            surf = pygame.Surface((radius * 2, radius * 2), pygame.SRCALPHA)
            pygame.draw.circle(surf, (*self.color, max(0, self.life)), (radius, radius), radius)
            surface.blit(surf, (int(self.x) - radius, int(self.y) - radius))

def draw_fog(screen, player_pixel_pos, screen_width, screen_height, radius=150):
    fog = pygame.Surface((screen_width, screen_height), pygame.SRCALPHA)
    fog.fill((0, 0, 0, 245)) # Dark fog
    
    # Cut out a circle for the light
    light = pygame.Surface((radius * 2, radius * 2), pygame.SRCALPHA)
    # Create a gradient circle
    for r in range(radius, 0, -2):
        alpha = int(255 * (1 - (r / radius)**2))
        pygame.draw.circle(light, (0, 0, 0, 255 - alpha), (radius, radius), r)
    
    fog.blit(light, (player_pixel_pos[0] - radius, player_pixel_pos[1] - radius), special_flags=pygame.BLEND_RGBA_MIN)
    screen.blit(fog, (0, 0))

def lerp(a, b, t):
    return a + (b - a) * t

def main():
    pygame.init()
    
    # Setup Display
    SCREEN_WIDTH, SCREEN_HEIGHT = 800, 800
    screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
    pygame.display.set_caption("Neon Cyber Maze")
    clock = pygame.time.Clock()
    
    level = 1
    maze_width, maze_height = 11, 11 # Start with 11x11, odd numbers for DFS maze
    
    def setup_level(w, h):
        maze = generate_maze(w, h)
        return maze, [0, 0], (w-1, h-1)
    
    maze, player_grid, goal = setup_level(maze_width, maze_height)
    
    # For smooth movement
    player_visual = [player_grid[0], player_grid[1]]
    moving = False
    move_t = 0.0
    move_speed = 0.15
    target_grid = list(player_grid)
    
    path = None
    particles = []
    
    score = 0
    font = pygame.font.SysFont("impact", 36)
    
    running = True
    while running:
        cell_w = SCREEN_WIDTH / maze_width
        cell_h = SCREEN_HEIGHT / maze_height
        
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_r:
                    maze, player_grid, goal = setup_level(maze_width, maze_height)
                    player_visual = [player_grid[0], player_grid[1]]
                    target_grid = list(player_grid)
                    path = None
                    moving = False
                elif event.key == pygame.K_SPACE:
                    path = astar(maze, tuple(player_grid), goal, maze_width, maze_height)
                
                # Input handling for smooth movement
                if not moving:
                    dx, dy = 0, 0
                    if event.key == pygame.K_UP:
                        dy = -1
                    elif event.key == pygame.K_DOWN:
                        dy = 1
                    elif event.key == pygame.K_LEFT:
                        dx = -1
                    elif event.key == pygame.K_RIGHT:
                        dx = 1
                    
                    if dx != 0 or dy != 0:
                        new_x = player_grid[0] + dx
                        new_y = player_grid[1] + dy
                        if 0 <= new_x < maze_width and 0 <= new_y < maze_height and maze[new_x][new_y] == 0:
                            target_grid = [new_x, new_y]
                            moving = True
                            move_t = 0.0

        # Update Movement
        if moving:
            move_t += move_speed
            if move_t >= 1.0:
                player_grid = list(target_grid)
                player_visual = list(target_grid)
                moving = False
                # Add a little burst of particles on landing
                px = (player_visual[0] + 0.5) * cell_w
                py = (player_visual[1] + 0.5) * cell_h
                for _ in range(5):
                    particles.append(Particle(px, py, NEON_PINK))
            else:
                player_visual[0] = lerp(player_grid[0], target_grid[0], move_t)
                player_visual[1] = lerp(player_grid[1], target_grid[1], move_t)
        
        # Check Win Condition
        if tuple(player_grid) == goal and not moving:
            score += level * 100
            level += 1
            # Increase maze size, cap at 31
            maze_width = min(31, maze_width + 4)
            maze_height = min(31, maze_height + 4)
            maze, player_grid, goal = setup_level(maze_width, maze_height)
            player_visual = [player_grid[0], player_grid[1]]
            target_grid = list(player_grid)
            path = None
            
        # Emit trail particles
        px = (player_visual[0] + 0.5) * cell_w
        py = (player_visual[1] + 0.5) * cell_h
        if random.random() < 0.3:
            particles.append(Particle(px, py, NEON_CYAN))
            
        for p in particles:
            p.update()
        particles = [p for p in particles if p.life > 0]

        # Draw Frame
        screen.fill(BG_COLOR)
        
        # Draw Maze
        for i in range(maze_width):
            for j in range(maze_height):
                # Using int for precise pixel snapping and removing gaps
                rect = (int(i * cell_w), int(j * cell_h), int(cell_w) + 1, int(cell_h) + 1)
                if maze[i][j] == 1:
                    pygame.draw.rect(screen, WALL_COLOR, rect)
                    # Neon borders for walls
                    pygame.draw.rect(screen, GRID_COLOR, rect, 1)
        
        # Draw Path
        if path:
            for p in path:
                rect = (int(p[0] * cell_w + cell_w*0.3), int(p[1] * cell_h + cell_h*0.3), int(cell_w*0.4), int(cell_h*0.4))
                draw_glow_rect(screen, NEON_PURPLE, rect, border_radius=int(cell_w*0.2), glow_radius=5)
        
        # Draw Goal
        goal_rect = (int(goal[0] * cell_w + cell_w*0.2), int(goal[1] * cell_h + cell_h*0.2), int(cell_w*0.6), int(cell_h*0.6))
        draw_glow_rect(screen, NEON_GREEN, goal_rect, border_radius=int(cell_w*0.1), glow_radius=15)
        
        # Draw Player
        player_rect = (int(player_visual[0] * cell_w + cell_w*0.25), int(player_visual[1] * cell_h + cell_h*0.25), int(cell_w*0.5), int(cell_h*0.5))
        draw_glow_rect(screen, NEON_PINK, player_rect, border_radius=int(cell_w*0.25), glow_radius=20)
        
        # Draw Particles
        for p in particles:
            p.draw(screen)
            
        # Draw Fog of War
        draw_fog(screen, (int(px), int(py)), SCREEN_WIDTH, SCREEN_HEIGHT, radius=200)
        
        # Draw UI
        level_text = font.render(f"Level: {level}", True, NEON_CYAN)
        score_text = font.render(f"Score: {score}", True, NEON_PINK)
        screen.blit(level_text, (10, 10))
        screen.blit(score_text, (10, 50))
        
        pygame.display.flip()
        clock.tick(60)
        
    pygame.quit()

if __name__ == "__main__":
    main()