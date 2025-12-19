import pygame
import sys
import math
import random

# 游戏常量
WIDTH, HEIGHT = 800, 400
FPS = 60
GROUND_HEIGHT = 50
GRAVITY = 0.5
JUMP_POWER = 12
MOVE_SPEED = 3

# 颜色定义
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
RED = (255, 0, 0)
GREEN = (0, 255, 0)
BLUE = (0, 0, 255)
YELLOW = (255, 255, 0)
ORANGE = (255, 165, 0)
PURPLE = (128, 0, 128)
SKY_BLUE = (135, 206, 235)
BROWN = (139, 69, 19)

# 游戏状态
MENU = 0
CHAR_SELECT = 1
GAME = 2
PAUSE = 3
GAME_OVER = 4

class Fighter:
    def __init__(self, x, y, color, is_player=True):
        self.start_x = x
        self.start_y = y
        self.x = x
        self.y = y
        self.color = color
        self.is_player = is_player
        self.hp = 100
        self.max_hp = 100

        # 移动状态
        self.vx = 0
        self.vy = 0
        self.on_ground = False
        self.facing_right = not is_player  # 玩家1朝右，AI朝左

        # 动作状态
        self.action = 'idle'  # idle, walk, jump, crouch, attack
        self.attack_type = None  # None, light_punch, heavy_punch, light_kick, heavy_kick
        self.attack_frame = 0
        self.hit_stun = 0
        self.invulnerable = 0

        # 连招系统
        self.input_buffer = []
        self.buffer_timer = 0
        self.combo_count = 0

        # 角色属性
        self.speed = MOVE_SPEED
        self.jump_power = JUMP_POWER
        self.attack_damage = {'light_punch': 5, 'heavy_punch': 12,
                              'light_kick': 6, 'heavy_kick': 10}

        # Hitbox和hurtbox
        self.hurtbox = pygame.Rect(0, 0, 30, 60)
        self.hitbox = pygame.Rect(0, 0, 0, 0)

    def update(self, keys, opponent):
        if self.hit_stun > 0:
            self.hit_stun -= 1
            self.vx *= 0.8
            return

        if self.invulnerable > 0:
            self.invulnerable -= 1

        # 更新输入缓冲
        self.update_input_buffer()

        # 玩家控制
        if self.is_player:
            self.handle_player_input(keys)
        else:
            self.handle_ai_input(opponent)

        # 应用重力
        self.apply_gravity()

        # 更新位置
        self.x += self.vx
        self.y += self.vy

        # 边界检测
        self.handle_boundaries()

        # 更新hitbox
        self.update_hitboxes()

        # 更新动作
        self.update_action()

    def update_input_buffer(self):
        self.buffer_timer -= 1
        if self.buffer_timer <= 0:
            self.input_buffer.clear()

    def handle_player_input(self, keys):
        # 移动控制
        self.vx = 0
        if keys[pygame.K_a]:
            self.vx = -self.speed
            self.facing_right = False
        if keys[pygame.K_d]:
            self.vx = self.speed
            self.facing_right = True

        # 跳跃
        if keys[pygame.K_w] and self.on_ground:
            self.jump()

        # 攻击控制
        if keys[pygame.K_j]:
            self.attack('light_punch')
        if keys[pygame.K_k]:
            self.attack('heavy_punch')
        if keys[pygame.K_u]:
            self.attack('light_kick')
        if keys[pygame.K_i]:
            self.attack('heavy_kick')

    def handle_ai_input(self, opponent):
        # 简单的AI逻辑
        distance = opponent.x - self.x
        self.vx = 0

        # 移动逻辑
        if abs(distance) > 100:
            # 靠近对手
            self.vx = self.speed if distance > 0 else -self.speed
            self.facing_right = distance > 0
        elif abs(distance) < 50:
            # 远离对手
            self.vx = -self.speed if distance > 0 else self.speed
            self.facing_right = not (distance > 0)

        # 跳跃逻辑
        if random.randint(0, 100) < 2 and self.on_ground:
            self.jump()

        # 攻击逻辑
        if random.randint(0, 100) < 5:
            attack_types = ['light_punch', 'heavy_punch', 'light_kick', 'heavy_kick']
            self.attack(random.choice(attack_types))

    def jump(self):
        self.vy = -self.jump_power
        self.on_ground = False
        self.action = 'jump'

    def apply_gravity(self):
        self.vy += GRAVITY
        if self.vy > 20:
            self.vy = 20

    def handle_boundaries(self):
        # 地面碰撞
        ground_y = HEIGHT - GROUND_HEIGHT - 60
        if self.y >= ground_y:
            self.y = ground_y
            self.vy = 0
            self.on_ground = True
        else:
            self.on_ground = False

        # 左右边界
        if self.x < 0:
            self.x = 0
        if self.x > WIDTH - 30:
            self.x = WIDTH - 30

    def attack(self, attack_type):
        if self.action != 'attack':
            self.action = 'attack'
            self.attack_type = attack_type
            self.attack_frame = 0
            self.combo_count += 1

            # 重置连招计数
            if self.combo_count > 3:
                self.combo_count = 0

    def update_hitboxes(self):
        # 更新hurtbox
        self.hurtbox.x = self.x
        self.hurtbox.y = self.y

        # 更新hitbox（根据攻击类型和帧数）
        if self.action == 'attack':
            # 只有在活跃帧才检测碰撞
            if 5 <= self.attack_frame <= 15:
                if self.attack_type in ['light_punch', 'heavy_punch']:
                    offset = 35 if self.facing_right else -35
                    width = 25 if self.attack_type == 'heavy_punch' else 20
                    self.hitbox = pygame.Rect(self.x + offset, self.y + 15, width, 15)
                else:  # kicks
                    offset = 30 if self.facing_right else -30
                    width = 30 if self.attack_type == 'heavy_kick' else 25
                    self.hitbox = pygame.Rect(self.x + offset, self.y + 40, width, 12)
            else:
                self.hitbox = pygame.Rect(0, 0, 0, 0)
        else:
            self.hitbox = pygame.Rect(0, 0, 0, 0)

    def update_action(self):
        # 更新动作状态
        if self.action == 'attack':
            self.attack_frame += 1
            if self.attack_frame >= 25:  # 攻击动画总长度
                self.action = 'idle'
                self.attack_type = None
                self.attack_frame = 0
        elif self.vx != 0 and self.on_ground:
            self.action = 'walk'
        elif not self.on_ground:
            self.action = 'jump'
        else:
            self.action = 'idle'

    def take_damage(self, damage):
        if self.invulnerable == 0:
            self.hp -= damage
            if self.hp < 0:
                self.hp = 0
            self.hit_stun = 15
            self.invulnerable = 30
            self.combo_count = 0

            # 击退
            self.vx = 8 if self.facing_right else -8

    def draw(self, screen):
        # 绘制hurtbox（调试用）
        # pygame.draw.rect(screen, RED, self.hurtbox, 1)

        # 绘制hitbox（调试用）
        # pygame.draw.rect(screen, GREEN, self.hitbox, 2)

        # 根据动作绘制角色
        if self.invulnerable % 5 == 0:  # 受伤闪烁
            # 绘制身体
            pygame.draw.rect(screen, self.color, (self.x, self.y + 20, 30, 40))

            # 绘制头部
            head_x = self.x + 15
            head_y = self.y + 10
            pygame.draw.circle(screen, self.color, (head_x, head_y), 10)

            # 绘制腿部
            if self.action == 'walk':
                # 移动中的腿
                leg_offset = math.sin(pygame.time.get_ticks() * 0.01) * 5
                pygame.draw.line(screen, self.color, (self.x + 10, self.y + 60),
                                 (self.x + 5 + leg_offset, self.y + 75), 4)
                pygame.draw.line(screen, self.color, (self.x + 20, self.y + 60),
                                 (self.x + 25 - leg_offset, self.y + 75), 4)
            else:
                # 站立的腿
                pygame.draw.line(screen, self.color, (self.x + 10, self.y + 60),
                                 (self.x + 5, self.y + 75), 4)
                pygame.draw.line(screen, self.color, (self.x + 20, self.y + 60),
                                 (self.x + 25, self.y + 75), 4)

            # 绘制手臂
            if self.action == 'attack':
                # 攻击中的手臂
                if self.attack_type in ['light_punch', 'heavy_punch']:
                    arm_length = 35 if self.attack_type == 'heavy_punch' else 28
                    if self.facing_right:
                        pygame.draw.line(screen, self.color, (self.x + 30, self.y + 30),
                                         (self.x + 30 + arm_length, self.y + 35), 6)
                        # 隐藏另一只手臂
                        pygame.draw.line(screen, self.color, (self.x, self.y + 30),
                                         (self.x, self.y + 35), 4)
                    else:
                        pygame.draw.line(screen, self.color, (self.x, self.y + 30),
                                         (self.x - arm_length, self.y + 35), 6)
                        # 隐藏另一只手臂
                        pygame.draw.line(screen, self.color, (self.x + 30, self.y + 30),
                                         (self.x + 30, self.y + 35), 4)
                else:  # 踢腿动作
                    if self.attack_type in ['light_kick', 'heavy_kick']:
                        leg_length = 35 if self.attack_type == 'heavy_kick' else 30
                        if self.facing_right:
                            pygame.draw.line(screen, self.color, (self.x + 20, self.y + 60),
                                             (self.x + 20 + leg_length, self.y + 55), 6)
                        else:
                            pygame.draw.line(screen, self.color, (self.x + 10, self.y + 60),
                                             (self.x + 10 - leg_length, self.y + 55), 6)
                    # 正常手臂
                    pygame.draw.line(screen, self.color, (self.x, self.y + 30),
                                     (self.x - 10, self.y + 35), 4)
                    pygame.draw.line(screen, self.color, (self.x + 30, self.y + 30),
                                     (self.x + 40, self.y + 35), 4)
            else:
                # 正常手臂
                pygame.draw.line(screen, self.color, (self.x, self.y + 30),
                                 (self.x - 10, self.y + 35), 4)
                pygame.draw.line(screen, self.color, (self.x + 30, self.y + 30),
                                 (self.x + 40, self.y + 35), 4)

class Game:
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT))
        pygame.display.set_caption("Pure Fighter")
        self.clock = pygame.time.Clock()
        self.state = MENU
        self.round = 1
        self.max_rounds = 3
        self.player1_score = 0
        self.ai_score = 0
        self.player1 = None
        self.ai_player = None
        self.particles = []

        # 加载字体
        try:
            self.font_large = pygame.font.Font(pygame.font.match_font('arial'), 74)
            self.font_medium = pygame.font.Font(pygame.font.match_font('arial'), 36)
            self.font_small = pygame.font.Font(pygame.font.match_font('arial'), 24)
        except:
            self.font_large = pygame.font.Font(None, 74)
            self.font_medium = pygame.font.Font(None, 36)
            self.font_small = pygame.font.Font(None, 24)

        # 角色选择
        self.available_characters = [
            {'color': BLUE, 'name': 'Blue Fighter', 'speed': 3, 'power': 1},
            {'color': RED, 'name': 'Red Fighter', 'speed': 2.5, 'power': 1.3},
            {'color': GREEN, 'name': 'Green Fighter', 'speed': 3.5, 'power': 0.8},
            {'color': YELLOW, 'name': 'Yellow Fighter', 'speed': 3, 'power': 1.1}
        ]
        self.selected_character = 0

    def run(self):
        while True:
            self.handle_events()

            if self.state == MENU:
                self.menu()
            elif self.state == CHAR_SELECT:
                self.character_selection()
            elif self.state == GAME:
                self.game_loop()
            elif self.state == PAUSE:
                self.pause()
            elif self.state == GAME_OVER:
                self.game_over()

            pygame.display.flip()
            self.clock.tick(FPS)

    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    pygame.quit()
                    sys.exit()
                if event.key == pygame.K_p and self.state == GAME:
                    self.state = PAUSE
                if event.key == pygame.K_r and self.state in [GAME_OVER, PAUSE]:
                    self.reset_game()

    def draw_background(self):
        # 渐变天空
        for y in range(HEIGHT - GROUND_HEIGHT):
            color = (135, 206, 235 - int(y * 235 / (HEIGHT - GROUND_HEIGHT)))
            pygame.draw.line(self.screen, color, (0, y), (WIDTH, y))

        # 地面
        ground_y = HEIGHT - GROUND_HEIGHT
        pygame.draw.rect(self.screen, BROWN, (0, ground_y, WIDTH, GROUND_HEIGHT))

        # 地面纹理
        for x in range(0, WIDTH, 20):
            pygame.draw.line(self.screen, (101, 67, 33), (x, ground_y), (x + 10, ground_y + 5))

    def menu(self):
        self.draw_background()

        # 标题
        text = self.font_large.render("PURE FIGHTER", True, WHITE)
        self.screen.blit(text, (WIDTH//2 - text.get_width()//2, 100))

        # 开始按钮
        text = self.font_medium.render("Press any key to start", True, WHITE)
        self.screen.blit(text, (WIDTH//2 - text.get_width()//2, 250))

        # 等待按键
        keys = pygame.key.get_pressed()
        if any(keys):
            self.state = CHAR_SELECT

    def character_selection(self):
        self.draw_background()

        # 标题
        text = self.font_medium.render("SELECT CHARACTER", True, WHITE)
        self.screen.blit(text, (WIDTH//2 - text.get_width()//2, 50))

        # 绘制角色选项
        for i, char in enumerate(self.available_characters):
            x = 100 + i * 150
            y = 150

            # 选中效果
            if i == self.selected_character:
                pygame.draw.rect(self.screen, YELLOW, (x - 5, y - 5, 80, 100), 3)

            # 绘制角色预览
            pygame.draw.rect(self.screen, char['color'], (x + 25, y + 20, 30, 40))
            pygame.draw.circle(self.screen, char['color'], (x + 40, y + 10), 10)

            # 角色名称
            text = self.font_small.render(char['name'], True, WHITE)
            self.screen.blit(text, (x, y + 70))

        # 提示
        text = self.font_small.render("← → to select, J to confirm", True, WHITE)
        self.screen.blit(text, (WIDTH//2 - text.get_width()//2, 320))

        # 处理输入
        keys = pygame.key.get_pressed()
        if keys[pygame.K_LEFT]:
            self.selected_character = (self.selected_character - 1) % len(self.available_characters)
            pygame.time.wait(200)
        if keys[pygame.K_RIGHT]:
            self.selected_character = (self.selected_character + 1) % len(self.available_characters)
            pygame.time.wait(200)
        if keys[pygame.K_j]:
            # 确认选择
            selected_char = self.available_characters[self.selected_character]
            self.player1 = Fighter(100, HEIGHT - GROUND_HEIGHT - 60, selected_char['color'])
            self.ai_player = Fighter(WIDTH - 130, HEIGHT - GROUND_HEIGHT - 60, RED, False)
            self.state = GAME

    def game_loop(self):
        self.draw_background()

        # 获取按键
        keys = pygame.key.get_pressed()

        # 更新玩家
        self.player1.update(keys, self.ai_player)
        self.ai_player.update(keys, self.player1)

        # 碰撞检测
        self.check_collisions()

        # 更新粒子效果
        self.update_particles()

        # 绘制玩家
        self.player1.draw(self.screen)
        self.ai_player.draw(self.screen)

        # 绘制UI
        self.draw_ui()

        # 检查游戏结束
        if self.player1.hp <= 0 or self.ai_player.hp <= 0:
            self.end_round()

    def check_collisions(self):
        # 玩家1攻击AI
        if self.player1.hitbox.width > 0 and self.player1.hitbox.colliderect(self.ai_player.hurtbox):
            damage = self.player1.attack_damage.get(self.player1.attack_type, 0)
            if damage > 0:
                print(f"Player 1 hits AI for {damage} damage!")  # 调试信息
                self.ai_player.take_damage(damage)
                self.create_hit_particles(self.ai_player.x, self.ai_player.y)
                # 重置攻击状态避免连续扣血
                self.player1.hitbox = pygame.Rect(0, 0, 0, 0)

        # AI攻击玩家1
        if self.ai_player.hitbox.width > 0 and self.ai_player.hitbox.colliderect(self.player1.hurtbox):
            damage = self.ai_player.attack_damage.get(self.ai_player.attack_type, 0)
            if damage > 0:
                print(f"AI hits Player 1 for {damage} damage!")  # 调试信息
                self.player1.take_damage(damage)
                self.create_hit_particles(self.player1.x, self.player1.y)
                # 重置攻击状态避免连续扣血
                self.ai_player.hitbox = pygame.Rect(0, 0, 0, 0)

    def create_hit_particles(self, x, y):
        for _ in range(8):
            angle = random.uniform(0, math.pi * 2)
            speed = random.uniform(2, 6)
            vx = math.cos(angle) * speed
            vy = math.sin(angle) * speed
            self.particles.append({
                'x': x + 15,
                'y': y + 30,
                'vx': vx,
                'vy': vy,
                'life': 30,
                'max_life': 30
            })

    def update_particles(self):
        for particle in self.particles[:]:
            particle['x'] += particle['vx']
            particle['y'] += particle['vy']
            particle['life'] -= 1
            if particle['life'] <= 0:
                self.particles.remove(particle)

            # 绘制粒子
            alpha = int(255 * (particle['life'] / particle['max_life']))
            # 创建临时Surface来绘制半透明粒子
            temp_surface = pygame.Surface((6, 6), pygame.SRCALPHA)
            pygame.draw.circle(temp_surface, (255, 255, 0, alpha), (3, 3), 3)
            self.screen.blit(temp_surface, (int(particle['x'])-3, int(particle['y'])-3))

    def draw_ui(self):
        # 绘制血条
        # 玩家1血条
        pygame.draw.rect(self.screen, RED, (50, 20, 300, 20))
        pygame.draw.rect(self.screen, GREEN, (50, 20, 300 * (self.player1.hp / self.player1.max_hp), 20))

        # AI血条
        pygame.draw.rect(self.screen, RED, (WIDTH - 350, 20, 300, 20))
        pygame.draw.rect(self.screen, GREEN, (WIDTH - 350, 20, 300 * (self.ai_player.hp / self.ai_player.max_hp), 20))

        # 局数显示
        text = self.font_medium.render(f"Round {self.round}/{self.max_rounds}", True, WHITE)
        self.screen.blit(text, (WIDTH//2 - text.get_width()//2, 50))

        # 分数显示
        text = self.font_medium.render(f"P1: {self.player1_score}", True, WHITE)
        self.screen.blit(text, (50, 50))
        text = self.font_medium.render(f"AI: {self.ai_score}", True, WHITE)
        self.screen.blit(text, (WIDTH - 150, 50))

    def end_round(self):
        # 确定胜者
        if self.player1.hp <= 0:
            self.ai_score += 1
            winner = "AI"
        else:
            self.player1_score += 1
            winner = "Player 1"

        print(f"Round {self.round} winner: {winner}")  # 调试信息

        # 检查是否游戏结束
        if self.player1_score >= 2 or self.ai_score >= 2:
            self.state = GAME_OVER
        else:
            self.round += 1
            # 重置角色位置和血量
            self.player1.x = self.player1.start_x
            self.player1.y = self.player1.start_y
            self.player1.hp = self.player1.max_hp
            self.ai_player.x = self.ai_player.start_x
            self.ai_player.y = self.ai_player.start_y
            self.ai_player.hp = self.ai_player.max_hp

    def pause(self):
        # 半透明背景
        s = pygame.Surface((WIDTH, HEIGHT))
        s.set_alpha(128)
        s.fill(BLACK)
        self.screen.blit(s, (0,0))

        text = self.font_large.render("PAUSED", True, WHITE)
        self.screen.blit(text, (WIDTH//2 - text.get_width()//2, 150))

        text = self.font_medium.render("Press P to continue, R to restart", True, WHITE)
        self.screen.blit(text, (WIDTH//2 - text.get_width()//2, 250))

    def game_over(self):
        self.draw_background()

        # 确定最终胜者
        final_winner = "Player 1" if self.player1_score > self.ai_score else "AI"

        text = self.font_large.render("GAME OVER", True, WHITE)
        self.screen.blit(text, (WIDTH//2 - text.get_width()//2, 100))

        text = self.font_large.render(f"{final_winner} WINS!", True, YELLOW)
        self.screen.blit(text, (WIDTH//2 - text.get_width()//2, 180))

        text = self.font_medium.render("Press R to restart, ESC to quit", True, WHITE)
        self.screen.blit(text, (WIDTH//2 - text.get_width()//2, 280))

    def reset_game(self):
        self.state = MENU
        self.round = 1
        self.player1_score = 0
        self.ai_score = 0
        self.player1 = None
        self.ai_player = None
        self.particles.clear()

if __name__ == "__main__":
    game = Game()
    game.run()