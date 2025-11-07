import pygame
import random
import sys
from collections import deque
from enum import Enum

# Initialize Pygame
pygame.init()

# Constants
WINDOW_WIDTH = 600
WINDOW_HEIGHT = 600
GRID_SIZE = 20
CELL_SIZE = WINDOW_WIDTH // GRID_SIZE

# Colors
BLACK = (30, 30, 30)
GREEN = (0, 255, 65)
LIGHT_GREEN = (0, 200, 50)
RED = (255, 68, 68)
YELLOW = (255, 255, 0)
WHITE = (255, 255, 255)
DARK_GRAY = (45, 45, 45)
BLUE = (100, 200, 255)

class GameMode(Enum):
    MENU = 1
    AI_PLAYING = 2
    PLAYER_PLAYING = 3
    GAME_OVER = 4

class AISnake:
    def __init__(self):
        self.body = [[GRID_SIZE // 2, GRID_SIZE // 2]]
        self.direction = (1, 0)
        self.visited_nodes = 0
    
    def move(self):
        head_x, head_y = self.body[0]
        new_head = [head_x + self.direction[0], head_y + self.direction[1]]
        self.body.insert(0, new_head)
    
    def shrink(self):
        if len(self.body) > 1:
            self.body.pop()
    
    def check_collision_walls(self):
        head_x, head_y = self.body[0]
        return head_x < 0 or head_x >= GRID_SIZE or head_y < 0 or head_y >= GRID_SIZE
    
    def check_collision_self(self):
        head = self.body[0]
        return head in self.body[1:]
    
    def bfs_pathfinding(self, food_pos):
        """
        BFS Algorithm to find shortest path from snake head to food.
        """
        start = tuple(self.body[0])
        goal = tuple(food_pos)
        
        if start == goal:
            return self.direction
        
        queue = deque([start])
        visited = {start}
        came_from = {start: None}
        self.visited_nodes = 0
        
        while queue:
            self.visited_nodes += 1
            current = queue.popleft()
            
            # Check all 4 directions
            for dx, dy in [(1, 0), (-1, 0), (0, 1), (0, -1)]:
                next_pos = (current[0] + dx, current[1] + dy)
                
                # Check boundaries
                if next_pos[0] < 0 or next_pos[0] >= GRID_SIZE or \
                   next_pos[1] < 0 or next_pos[1] >= GRID_SIZE:
                    continue
                
                # Check if already visited
                if next_pos in visited:
                    continue
                
                # Check if body blocks (except tail, which will move)
                if list(next_pos) in self.body[:-1]:
                    continue
                
                visited.add(next_pos)
                came_from[next_pos] = current
                queue.append(next_pos)
                
                if next_pos == goal:
                    # Reconstruct path
                    path = []
                    current = goal
                    while came_from[current] is not None:
                        path.append(current)
                        current = came_from[current]
                    path.reverse()
                    
                    if path:
                        next_move = path[0]
                        dx = next_move[0] - start[0]
                        dy = next_move[1] - start[1]
                        self.direction = (dx, dy)
                    return self.direction
        
        # No path found, return current direction
        return self.direction

class PlayerSnake:
    def __init__(self):
        self.body = [[GRID_SIZE // 2, GRID_SIZE // 2]]
        self.direction = (1, 0)
        self.next_direction = (1, 0)
    
    def move(self):
        if (self.next_direction[0] * -1, self.next_direction[1] * -1) != self.direction:
            self.direction = self.next_direction
        
        head_x, head_y = self.body[0]
        new_head = [head_x + self.direction[0], head_y + self.direction[1]]
        self.body.insert(0, new_head)
    
    def shrink(self):
        if len(self.body) > 1:
            self.body.pop()
    
    def check_collision_walls(self):
        head_x, head_y = self.body[0]
        return head_x < 0 or head_x >= GRID_SIZE or head_y < 0 or head_y >= GRID_SIZE
    
    def check_collision_self(self):
        head = self.body[0]
        return head in self.body[1:]

class SnakeGame:
    def __init__(self):
        self.screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT + 100))
        pygame.display.set_caption("AI Snake Game with BFS Pathfinding")
        self.clock = pygame.time.Clock()
        self.font_large = pygame.font.SysFont('arial', 48, bold=True)
        self.font_medium = pygame.font.SysFont('arial', 32)
        self.font_small = pygame.font.SysFont('arial', 20)
        
        self.game_mode = GameMode.MENU
        self.ai_snake = None
        self.player_snake = None
        self.food = None
        self.score = 0
        self.ai_visited = 0
        self.speed = 10
    
    def generate_food(self, snake_body):
        """Generate food position that doesn't overlap with snake"""
        while True:
            x = random.randint(0, GRID_SIZE - 1)
            y = random.randint(0, GRID_SIZE - 1)
            food_pos = [x, y]
            
            if food_pos not in snake_body:
                return food_pos
    
    def reset_ai_game(self):
        """Initialize AI game mode"""
        self.ai_snake = AISnake()
        self.food = self.generate_food(self.ai_snake.body)
        self.score = 0
        self.speed = 10
        self.game_mode = GameMode.AI_PLAYING
    
    def reset_player_game(self):
        """Initialize Player game mode"""
        self.player_snake = PlayerSnake()
        self.food = self.generate_food(self.player_snake.body)
        self.score = 0
        self.speed = 10
        self.game_mode = GameMode.PLAYER_PLAYING
    
    def handle_input(self):
        """Handle all keyboard and mouse events"""
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return False
            
            if event.type == pygame.KEYDOWN:
                if self.game_mode == GameMode.MENU:
                    if event.key == pygame.K_a:
                        self.reset_ai_game()
                    elif event.key == pygame.K_p:
                        self.reset_player_game()
                
                elif self.game_mode == GameMode.PLAYER_PLAYING:
                    if event.key == pygame.K_UP and self.player_snake.direction[1] == 0:
                        self.player_snake.next_direction = (0, -1)
                    elif event.key == pygame.K_DOWN and self.player_snake.direction[1] == 0:
                        self.player_snake.next_direction = (0, 1)
                    elif event.key == pygame.K_LEFT and self.player_snake.direction[0] == 0:
                        self.player_snake.next_direction = (-1, 0)
                    elif event.key == pygame.K_RIGHT and self.player_snake.direction[0] == 0:
                        self.player_snake.next_direction = (1, 0)
                
                elif self.game_mode == GameMode.GAME_OVER:
                    if event.key == pygame.K_SPACE:
                        self.game_mode = GameMode.MENU
        
        return True
    
    def update(self):
        """Update game state based on current mode"""
        if self.game_mode == GameMode.AI_PLAYING:
            # AI makes a move using BFS
            self.ai_snake.bfs_pathfinding(self.food)
            self.ai_snake.move()
            
            # Check if AI ate food
            if self.ai_snake.body[0] == self.food:
                self.score += 1
                self.speed = min(20, 10 + self.score // 3)
                self.food = self.generate_food(self.ai_snake.body)
                self.ai_visited = self.ai_snake.visited_nodes
            else:
                self.ai_snake.shrink()
            
            # Check collisions
            if self.ai_snake.check_collision_walls() or self.ai_snake.check_collision_self():
                self.game_mode = GameMode.GAME_OVER
        
        elif self.game_mode == GameMode.PLAYER_PLAYING:
            # Player moves
            self.player_snake.move()
            
            # Check if player ate food
            if self.player_snake.body[0] == self.food:
                self.score += 1
                self.speed = min(20, 10 + self.score // 3)
                self.food = self.generate_food(self.player_snake.body)
            else:
                self.player_snake.shrink()
            
            # Check collisions
            if self.player_snake.check_collision_walls() or self.player_snake.check_collision_self():
                self.game_mode = GameMode.GAME_OVER
    
    def draw_menu(self):
        """Draw main menu"""
        self.screen.fill(BLACK)
        
        title = self.font_large.render("SNAKE GAME", True, GREEN)
        subtitle = self.font_medium.render("AI or Player", True, LIGHT_GREEN)
        ai_option = self.font_small.render("Press A - Watch AI Play (BFS)", True, BLUE)
        player_option = self.font_small.render("Press P - Play Yourself", True, YELLOW)
        
        self.screen.blit(title, (WINDOW_WIDTH // 2 - title.get_width() // 2, 100))
        self.screen.blit(subtitle, (WINDOW_WIDTH // 2 - subtitle.get_width() // 2, 180))
        self.screen.blit(ai_option, (WINDOW_WIDTH // 2 - ai_option.get_width() // 2, 300))
        self.screen.blit(player_option, (WINDOW_WIDTH // 2 - player_option.get_width() // 2, 360))
    
    def draw_game(self):
        """Draw active game"""
        self.screen.fill(BLACK)
        
        # Draw grid
        for x in range(0, WINDOW_WIDTH, CELL_SIZE):
            pygame.draw.line(self.screen, DARK_GRAY, (x, 0), (x, WINDOW_HEIGHT))
        for y in range(0, WINDOW_HEIGHT, CELL_SIZE):
            pygame.draw.line(self.screen, DARK_GRAY, (0, y), (WINDOW_WIDTH, y))
        
        # Draw food
        food_x = self.food[0] * CELL_SIZE
        food_y = self.food[1] * CELL_SIZE
        pygame.draw.rect(self.screen, RED, (food_x, food_y, CELL_SIZE, CELL_SIZE))
        
        # Draw snake (AI or Player)
        if self.game_mode == GameMode.AI_PLAYING:
            snake_body = self.ai_snake.body
        else:
            snake_body = self.player_snake.body
        
        for i, segment in enumerate(snake_body):
            x = segment[0] * CELL_SIZE
            y = segment[1] * CELL_SIZE
            if i == 0:  # Head
                pygame.draw.rect(self.screen, GREEN, (x, y, CELL_SIZE, CELL_SIZE))
            else:  # Body
                pygame.draw.rect(self.screen, LIGHT_GREEN, (x + 2, y + 2, CELL_SIZE - 4, CELL_SIZE - 4))
        
        # Draw score and info
        score_text = self.font_small.render(f"Score: {self.score}", True, WHITE)
        self.screen.blit(score_text, (10, WINDOW_HEIGHT + 15))
        
        if self.game_mode == GameMode.AI_PLAYING:
            info_text = self.font_small.render(f"BFS Nodes: {self.ai_visited}", True, BLUE)
            self.screen.blit(info_text, (WINDOW_WIDTH - 220, WINDOW_HEIGHT + 15))
    
    def draw_game_over(self):
        """Draw game over screen"""
        self.draw_game()
        
        # Draw overlay
        overlay = pygame.Surface((WINDOW_WIDTH, WINDOW_HEIGHT))
        overlay.set_alpha(180)
        overlay.fill(BLACK)
        self.screen.blit(overlay, (0, 0))
        
        game_over_text = self.font_large.render("GAME OVER", True, RED)
        score_text = self.font_medium.render(f"Final Score: {self.score}", True, WHITE)
        restart_text = self.font_small.render("Press SPACE to return to menu", True, YELLOW)
        
        self.screen.blit(game_over_text, (WINDOW_WIDTH // 2 - game_over_text.get_width() // 2, 150))
        self.screen.blit(score_text, (WINDOW_WIDTH // 2 - score_text.get_width() // 2, 250))
        self.screen.blit(restart_text, (WINDOW_WIDTH // 2 - restart_text.get_width() // 2, 350))
    
    def draw(self):
        """Main draw function"""
        if self.game_mode == GameMode.MENU:
            self.draw_menu()
        elif self.game_mode == GameMode.AI_PLAYING or self.game_mode == GameMode.PLAYER_PLAYING:
            self.draw_game()
        elif self.game_mode == GameMode.GAME_OVER:
            self.draw_game_over()
        
        pygame.display.update()
    
    def run(self):
        """Main game loop"""
        running = True
        while running:
            running = self.handle_input()
            self.update()
            self.draw()
            self.clock.tick(self.speed)
        
        pygame.quit()
        sys.exit()

if __name__ == "__main__":
    game = SnakeGame()
    game.run()
