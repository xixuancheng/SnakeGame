"""
贪吃蛇游戏 - 大二Python课程作业
技术点：
1. 新技术：pygame（未在课堂讲授的游戏库）
2. 数据持久化：最高分保存为 JSON 文件
3. 异常处理：文件读写时的异常捕获
4. 面向对象：定义了 Snake 和 Game 两个类
5. 代码规范：所有函数/类都有 docstring 和关键注释
"""

import pygame
import random
import json
import os

# ----------------------------- 1. 蛇类（封装蛇的行为）-----------------------------
class Snake:
    """贪吃蛇类：管理蛇的身体坐标、移动、转向、增长和自身碰撞检测"""
    
    def __init__(self, start_pos, block_size):
        """
        初始化蛇
        :param start_pos: 蛇头起始坐标（格子坐标，如 (10,7)）
        :param block_size: 每个格子的像素大小（用于绘图）
        """
        self.block_size = block_size
        # 蛇的身体：列表中的每个元素是一个 [x, y] 坐标，索引0为蛇头
        self.body = [list(start_pos)]
        # 当前移动方向：(1,0) 表示向右，(-1,0)左，(0,1)下，(0,-1)上
        self.direction = (1, 0)
        # 增长标志：吃到食物后设为 True，下次移动时不删除尾部实现增长
        self.grow_flag = False

    def move(self):
        """蛇移动一步：插入新头，根据增长标志决定是否删除尾部"""
        # 复制蛇头坐标，避免修改原列表
        head = self.body[0].copy()
        # 按当前方向计算新蛇头位置
        head[0] += self.direction[0]
        head[1] += self.direction[1]
        # 将新头插入列表最前面
        self.body.insert(0, head)
        # 如果没有增长标志，则删除尾部（保持长度不变）
        if not self.grow_flag:
            self.body.pop()
        else:
            # 已增长，重置标志
            self.grow_flag = False

    def grow(self):
        """设置增长标志，下次移动时蛇会变长一节"""
        self.grow_flag = True

    def check_self_collision(self):
        """
        检查蛇头是否碰到自己的身体
        :return: True 表示撞到自己，游戏结束
        """
        head = self.body[0]
        # 如果蛇头坐标出现在身体的其他部分（切片[1:]），则碰撞
        return head in self.body[1:]

    def change_direction(self, new_dir):
        """
        改变移动方向，防止反向（比如向右时不能立即向左）
        :param new_dir: 新方向元组，如 (0,-1) 表示向上
        """
        # 如果新方向的反方向不等于当前方向，则允许改变
        if (new_dir[0] * -1, new_dir[1] * -1) != self.direction:
            self.direction = new_dir

    def draw(self, screen, color):
        """
        在屏幕上绘制蛇
        :param screen: pygame 的显示表面
        :param color: RGB 颜色元组，如 (0,255,0) 绿色
        """
        for segment in self.body:
            # 每个格子是一个矩形：x, y, 宽, 高
            pygame.draw.rect(screen, color,
                             (segment[0] * self.block_size,
                              segment[1] * self.block_size,
                              self.block_size, self.block_size))


# ----------------------------- 2. 游戏类（管理整个游戏流程）-----------------------------
class Game:
    """游戏主控类：负责窗口创建、事件循环、食物生成、分数管理、最高分持久化等"""
    
    def __init__(self, width=20, height=15, block_size=40):
        """
        初始化游戏参数
        :param width:  游戏区域宽度（格子数）
        :param height: 游戏区域高度（格子数）
        :param block_size: 每个格子的像素大小
        """
        self.width = width
        self.height = height
        self.block_size = block_size
        # 窗口像素大小 = 格子数 * 格子像素
        self.screen_size = (width * block_size, height * block_size)
        self.screen = None        # 窗口对象
        self.clock = None         # 游戏时钟（控制帧率）
        self.snake = None         # Snake 实例
        self.food_pos = None      # 食物坐标 (x,y)
        self.score = 0            # 当前得分
        self.high_score = self.load_high_score()  # 最高分（从文件加载）

    # ---------- 数据持久化部分（JSON + 异常处理）----------
    def load_high_score(self):
        """
        从文件 highscore.json 加载最高分
        若文件不存在或格式错误，返回 0（异常处理）
        :return: 最高分整数
        """
        # 文件不存在则直接返回0
        if not os.path.exists("highscore.json"):
            return 0
        try:
            with open("highscore.json", "r") as f:
                data = json.load(f)
                return data.get("high_score", 0)
        except (json.JSONDecodeError, FileNotFoundError, IOError) as e:
            # 捕获JSON解析错误、文件找不到、IO错误，打印信息并返回0
            print(f"读取最高分失败，将使用0: {e}")
            return 0

    def save_high_score(self):
        """将当前最高分保存到 highscore.json 文件（异常处理）"""
        try:
            with open("highscore.json", "w") as f:
                json.dump({"high_score": self.high_score}, f)
        except IOError as e:
            print(f"保存最高分失败: {e}")

    # ---------- 食物生成 ----------
    def generate_food(self):
        """
        随机生成食物位置，保证食物不会出现在蛇的身体上
        """
        while True:
            x = random.randint(0, self.width - 1)
            y = random.randint(0, self.height - 1)
            # 如果生成的位置不在蛇身体列表中，则接受
            if [x, y] not in self.snake.body:
                self.food_pos = (x, y)
                break

    # ---------- 分数更新 ----------
    def update_score(self):
        """当前分数加1，若超过最高分则更新并保存"""
        self.score += 1
        if self.score > self.high_score:
            self.high_score = self.score
            self.save_high_score()   # 打破纪录立即保存

    # ---------- 碰撞检测 ----------
    def check_boundary_collision(self):
        """
        检测蛇头是否超出游戏区域边界
        :return: True 表示撞墙
        """
        head = self.snake.body[0]
        return (head[0] < 0 or head[0] >= self.width or
                head[1] < 0 or head[1] >= self.height)

    def check_food_collision(self):
        """
        检测蛇头是否与食物坐标重合
        若重合则加分、蛇增长、重新生成食物
        :return: True 表示吃到食物
        """
        if self.snake.body[0][0] == self.food_pos[0] and self.snake.body[0][1] == self.food_pos[1]:
            self.update_score()
            self.snake.grow()
            self.generate_food()
            return True
        return False

    # ---------- 游戏结束画面 ----------
    def game_over_screen(self):
        """
        显示 GAME OVER 文字，暂停3秒后自动退出
        为了用户体验，不强制按键重启
        """
        # 创建大字体对象
        font_big = pygame.font.Font(None, 72)
        game_over_text = font_big.render("GAME OVER", True, (255, 0, 0))
        # 计算文字居中位置
        text_rect = game_over_text.get_rect(center=(self.screen_size[0]//2, self.screen_size[1]//2))
        self.screen.blit(game_over_text, text_rect)
        pygame.display.flip()
        # 等待3秒（3000毫秒）
        pygame.time.wait(3000)

    # ---------- 游戏主循环 ----------
    def run(self):
        """
        游戏主入口：初始化 pygame，进入事件循环，更新逻辑，绘制画面
        """
        # 初始化 pygame 模块
        pygame.init()
        # 创建游戏窗口
        self.screen = pygame.display.set_mode(self.screen_size)
        pygame.display.set_caption("贪吃蛇 - 大二作业")   # 窗口标题
        self.clock = pygame.time.Clock()

        # 初始化蛇：起始位置在屏幕中央（格子坐标）
        start_x = self.width // 2
        start_y = self.height // 2
        self.snake = Snake([start_x, start_y], self.block_size)
        self.generate_food()   # 生成第一个食物
        self.score = 0

        running = True
        game_over = False
        FPS = 5   # 帧率，控制游戏速度（原10的一半，更慢更易玩）

        # 主循环
        while running:
            # ---------- 事件处理（键盘操作）----------
            for event in pygame.event.get():
                if event.type == pygame.QUIT:   # 点击关闭按钮
                    running = False
                elif event.type == pygame.KEYDOWN and not game_over:
                    # 只有游戏未结束时，方向键才起作用
                    if event.key == pygame.K_UP:
                        self.snake.change_direction((0, -1))
                    elif event.key == pygame.K_DOWN:
                        self.snake.change_direction((0, 1))
                    elif event.key == pygame.K_LEFT:
                        self.snake.change_direction((-1, 0))
                    elif event.key == pygame.K_RIGHT:
                        self.snake.change_direction((1, 0))

            # ---------- 游戏结束时处理 ----------
            if game_over:
                self.game_over_screen()
                running = False   # 结束主循环，退出游戏
                continue

            # ---------- 游戏逻辑更新 ----------
            self.snake.move()
            # 先检测碰撞（边界或自身），若发生则标记游戏结束
            if self.check_boundary_collision() or self.snake.check_self_collision():
                game_over = True
                continue
            # 检测是否吃到食物（内部会更新分数、蛇长、新食物）
            self.check_food_collision()

            # ---------- 绘制画面 ----------
            # 背景填充黑色
            self.screen.fill((0, 0, 0))
            # 绘制蛇（绿色）
            self.snake.draw(self.screen, (0, 255, 0))
            # 绘制食物（红色方块）
            pygame.draw.rect(self.screen, (255, 0, 0),
                             (self.food_pos[0] * self.block_size,
                              self.food_pos[1] * self.block_size,
                              self.block_size, self.block_size))

            # 显示当前分数和最高分
            font = pygame.font.Font(None, 36)
            score_text = font.render(f"Score: {self.score}  High: {self.high_score}", True, (255, 255, 255))
            self.screen.blit(score_text, (10, 10))

            # 刷新屏幕
            pygame.display.flip()
            # 控制帧率，从而控制蛇的移动速度
            self.clock.tick(FPS)

        # 退出 pygame
        pygame.quit()


# ----------------------------- 3. 程序入口 -----------------------------
if __name__ == "__main__":
    # 创建游戏实例并运行
    game = Game(width=20, height=15, block_size=40)
    game.run()