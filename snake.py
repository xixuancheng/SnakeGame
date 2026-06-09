"""
贪吃蛇游戏 - 极简版（无重启/退出按键，游戏结束后自动关闭）
包含：最高分保存（JSON）、面向对象、异常处理
运行前请安装pygame: pip install pygame
"""

import pygame
import random
import json
import os

class Snake:
    def __init__(self, start_pos, block_size):
        self.block_size = block_size
        self.body = [list(start_pos)]
        self.direction = (1, 0)
        self.grow_flag = False

    def move(self):
        head = self.body[0].copy()
        head[0] += self.direction[0]
        head[1] += self.direction[1]
        self.body.insert(0, head)
        if not self.grow_flag:
            self.body.pop()
        else:
            self.grow_flag = False

    def grow(self):
        self.grow_flag = True

    def check_self_collision(self):
        head = self.body[0]
        return head in self.body[1:]

    def change_direction(self, new_dir):
        if (new_dir[0] * -1, new_dir[1] * -1) != self.direction:
            self.direction = new_dir

    def draw(self, screen, color):
        for segment in self.body:
            pygame.draw.rect(screen, color,
                             (segment[0] * self.block_size,
                              segment[1] * self.block_size,
                              self.block_size, self.block_size))


class Game:
    def __init__(self, width=20, height=15, block_size=40):
        self.width = width
        self.height = height
        self.block_size = block_size
        self.screen_size = (width * block_size, height * block_size)
        self.screen = None
        self.clock = None
        self.snake = None
        self.food_pos = None
        self.score = 0
        self.high_score = self.load_high_score()

    def load_high_score(self):
        if not os.path.exists("highscore.json"):
            return 0
        try:
            with open("highscore.json", "r") as f:
                data = json.load(f)
                return data.get("high_score", 0)
        except:
            return 0

    def save_high_score(self):
        try:
            with open("highscore.json", "w") as f:
                json.dump({"high_score": self.high_score}, f)
        except:
            pass

    def generate_food(self):
        while True:
            x = random.randint(0, self.width - 1)
            y = random.randint(0, self.height - 1)
            if [x, y] not in self.snake.body:
                self.food_pos = (x, y)
                break

    def update_score(self):
        self.score += 1
        if self.score > self.high_score:
            self.high_score = self.score
            self.save_high_score()

    def check_boundary_collision(self):
        head = self.snake.body[0]
        return (head[0] < 0 or head[0] >= self.width or
                head[1] < 0 or head[1] >= self.height)

    def check_food_collision(self):
        if self.snake.body[0][0] == self.food_pos[0] and self.snake.body[0][1] == self.food_pos[1]:
            self.update_score()
            self.snake.grow()
            self.generate_food()
            return True
        return False

    def game_over_screen(self):
        """显示 GAME OVER，等待3秒后返回"""
        font_big = pygame.font.Font(None, 72)
        game_over_text = font_big.render("GAME OVER", True, (255, 0, 0))
        text_rect = game_over_text.get_rect(center=(self.screen_size[0]//2, self.screen_size[1]//2))
        self.screen.blit(game_over_text, text_rect)
        pygame.display.flip()
        pygame.time.wait(3000)  # 等待3秒

    def run(self):
        pygame.init()
        self.screen = pygame.display.set_mode(self.screen_size)
        pygame.display.set_caption("贪吃蛇 - 大二作业")
        self.clock = pygame.time.Clock()

        start_x = self.width // 2
        start_y = self.height // 2
        self.snake = Snake([start_x, start_y], self.block_size)
        self.generate_food()
        self.score = 0

        running = True
        game_over = False
        FPS = 5   # 速度改为原来一半（原10）

        while running:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                elif event.type == pygame.KEYDOWN and not game_over:
                    if event.key == pygame.K_UP:
                        self.snake.change_direction((0, -1))
                    elif event.key == pygame.K_DOWN:
                        self.snake.change_direction((0, 1))
                    elif event.key == pygame.K_LEFT:
                        self.snake.change_direction((-1, 0))
                    elif event.key == pygame.K_RIGHT:
                        self.snake.change_direction((1, 0))

            if game_over:
                self.game_over_screen()
                running = False
                continue

            self.snake.move()
            if self.check_boundary_collision() or self.snake.check_self_collision():
                game_over = True
                continue

            self.check_food_collision()

            self.screen.fill((0, 0, 0))
            self.snake.draw(self.screen, (0, 255, 0))
            pygame.draw.rect(self.screen, (255, 0, 0),
                             (self.food_pos[0] * self.block_size,
                              self.food_pos[1] * self.block_size,
                              self.block_size, self.block_size))

            font = pygame.font.Font(None, 36)
            score_text = font.render(f"Score: {self.score}  High: {self.high_score}", True, (255, 255, 255))
            self.screen.blit(score_text, (10, 10))

            pygame.display.flip()
            self.clock.tick(FPS)

        pygame.quit()


if __name__ == "__main__":
    game = Game(width=20, height=15, block_size=40)
    game.run()