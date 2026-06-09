"""
贪吃蛇游戏 - 适合初学者的pygame实现
包含：最高分保存（JSON）、面向对象（Snake类、Game类）、异常处理、键盘控制
运行前请确保已安装pygame: pip install pygame
"""

import pygame
import random
import json
import os

# ----------------------------- 1. 定义Snake类（体现封装）-----------------------------
class Snake:
    """蛇的管理类：移动、增长、碰撞检测（自身）"""
    def __init__(self, start_pos, block_size):
        """
        :param start_pos: 起始坐标 (x, y)，单位是格子数（不是像素）
        :param block_size: 每个格子的大小（像素）
        """
        self.block_size = block_size
        # 蛇的身体：每个元素是一段身体的格子坐标，列表第一个是头
        self.body = [list(start_pos)]
        self.direction = (1, 0)  # 初始向右移动 (x方向, y方向)
        self.grow_flag = False    # 是否需要增长（吃到食物后设为True）

    def move(self):
        """移动蛇：根据当前方向插入新头，如果不需要增长则删除尾；否则保留尾（增长）"""
        head = self.body[0].copy()
        # 计算新头位置
        head[0] += self.direction[0]
        head[1] += self.direction[1]
        self.body.insert(0, head)   # 新头插入到最前面
        if not self.grow_flag:
            self.body.pop()          # 没吃到食物，删除尾巴
        else:
            self.grow_flag = False   # 已增长，重置标志

    def grow(self):
        """设置增长标志，下次移动时长一截"""
        self.grow_flag = True

    def check_self_collision(self):
        """检查蛇头是否碰到自己的身体"""
        head = self.body[0]
        return head in self.body[1:]

    def change_direction(self, new_dir):
        """改变方向，不能反向（例如向右时不能直接向左）"""
        if (new_dir[0] * -1, new_dir[1] * -1) != self.direction:
            self.direction = new_dir

    def draw(self, screen, color):
        """在屏幕上绘制蛇"""
        for segment in self.body:
            pygame.draw.rect(screen, color,
                             (segment[0] * self.block_size,
                              segment[1] * self.block_size,
                              self.block_size, self.block_size))


# ----------------------------- 2. 定义Game类（管理游戏整体逻辑）-----------------------------
class Game:
    """游戏主控类：初始化、事件循环、食物生成、分数、最高分读写"""
    def __init__(self, width=20, height=15, block_size=40):
        """
        :param width:  格子宽（多少个格子）
        :param height: 格子高（多少个格子）
        :param block_size: 每个格子的像素大小
        """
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
        """从文件加载最高分（数据持久化 + 异常处理）"""
        if not os.path.exists("highscore.json"):
            return 0
        try:
            with open("highscore.json", "r") as f:
                data = json.load(f)
                return data.get("high_score", 0)
        except (json.JSONDecodeError, FileNotFoundError, IOError) as e:
            print(f"读取最高分失败，将使用0: {e}")
            return 0

    def save_high_score(self):
        """保存最高分到文件"""
        try:
            with open("highscore.json", "w") as f:
                json.dump({"high_score": self.high_score}, f)
        except IOError as e:
            print(f"保存最高分失败: {e}")

    def generate_food(self):
        """随机生成食物位置，确保不在蛇身上"""
        while True:
            x = random.randint(0, self.width - 1)
            y = random.randint(0, self.height - 1)
            if [x, y] not in self.snake.body:
                self.food_pos = (x, y)
                break

    def update_score(self):
        """更新当前分数，并更新最高分"""
        self.score += 1
        if self.score > self.high_score:
            self.high_score = self.score
            self.save_high_score()   # 打破纪录时立即保存

    def check_boundary_collision(self):
        """检查是否撞墙"""
        head = self.snake.body[0]
        return (head[0] < 0 or head[0] >= self.width or
                head[1] < 0 or head[1] >= self.height)

    def check_food_collision(self):
        """检查蛇头是否吃到食物，若吃到则更新分数、增长蛇、重新生成食物"""
        if self.snake.body[0][0] == self.food_pos[0] and self.snake.body[0][1] == self.food_pos[1]:
            self.update_score()
            self.snake.grow()
            self.generate_food()
            return True
        return False

    def draw_game_over(self):
        """显示游戏结束画面和提示文字"""
        # 半透明遮罩（可选，为了美观）
        overlay = pygame.Surface(self.screen_size)
        overlay.set_alpha(128)
        overlay.fill((0, 0, 0))
        self.screen.blit(overlay, (0, 0))
        
        # 显示 GAME OVER
        font_big = pygame.font.Font(None, 72)
        game_over_text = font_big.render("GAME OVER", True, (255, 0, 0))
        text_rect = game_over_text.get_rect(center=(self.screen_size[0]//2, self.screen_size[1]//2 - 40))
        self.screen.blit(game_over_text, text_rect)
        
        # 显示提示（R 重玩，Q 退出）
        font_small = pygame.font.Font(None, 36)
        hint_text = font_small.render("Press R to Restart, Q to Quit", True, (255, 255, 255))
        hint_rect = hint_text.get_rect(center=(self.screen_size[0]//2, self.screen_size[1]//2 + 40))
        self.screen.blit(hint_text, hint_rect)
        
        pygame.display.flip()

    def run(self):
        """游戏主循环"""
        pygame.init()
        self.screen = pygame.display.set_mode(self.screen_size)
        pygame.display.set_caption("贪吃蛇 - 大二作业")
        self.clock = pygame.time.Clock()

        # 初始化蛇（位置在屏幕中间）
        start_x = self.width // 2
        start_y = self.height // 2
        self.snake = Snake([start_x, start_y], self.block_size)
        self.generate_food()  # 随机生成第一个食物
        self.score = 0

        running = True
        game_over = False
        FPS = 5  # 游戏速度，数字越大越快

        # 主循环
        while running:
            # ---------- 事件处理（键盘控制）----------
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                elif event.type == pygame.KEYDOWN:
                    if game_over:
                        if event.key == pygame.K_r:
                            # 重新启动游戏
                            self.__init__(self.width, self.height, self.block_size)
                            self.run()
                            return
                        elif event.key == pygame.K_q:
                            running = False
                    else:
                        # 只在游戏未结束时处理方向键
                        if event.key == pygame.K_UP:
                            self.snake.change_direction((0, -1))
                        elif event.key == pygame.K_DOWN:
                            self.snake.change_direction((0, 1))
                        elif event.key == pygame.K_LEFT:
                            self.snake.change_direction((-1, 0))
                        elif event.key == pygame.K_RIGHT:
                            self.snake.change_direction((1, 0))

            if game_over:
                self.draw_game_over()
                continue  # 游戏结束状态不更新逻辑，只等待按键

            # ---------- 游戏逻辑更新 ----------
            self.snake.move()
            # 碰撞检测（先检测边界或自身）
            if self.check_boundary_collision() or self.snake.check_self_collision():
                game_over = True
                continue

            self.check_food_collision()

            # ---------- 绘制画面 ----------
            self.screen.fill((0, 0, 0))          # 黑色背景
            self.snake.draw(self.screen, (0, 255, 0))  # 绿色蛇
            # 绘制食物（红色方块）
            pygame.draw.rect(self.screen, (255, 0, 0),
                             (self.food_pos[0] * self.block_size,
                              self.food_pos[1] * self.block_size,
                              self.block_size, self.block_size))

            # 显示分数和最高分
            font = pygame.font.Font(None, 36)
            score_text = font.render(f"Score: {self.score}  High: {self.high_score}", True, (255, 255, 255))
            self.screen.blit(score_text, (10, 10))

            pygame.display.flip()
            self.clock.tick(FPS)

        pygame.quit()


# ----------------------------- 3. 程序入口 -----------------------------
if __name__ == "__main__":
    # 实例化游戏并运行
    game = Game(width=20, height=15, block_size=40)
    game.run()