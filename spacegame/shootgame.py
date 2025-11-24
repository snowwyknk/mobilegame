import pygame
import random
import sys
import math

# Инициализация pygame
pygame.init()

try:
    # Для телефон
    import android
    info = pygame.display.Info()
    WIDTH, HEIGHT = info.current_w, info.current_h
    screen = pygame.display.set_mode((WIDTH, HEIGHT), pygame.FULLSCREEN)
    IS_PHONE = True
except:
    # Для компьютера - окно с размером телефона
    WIDTH, HEIGHT = 400, 700
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    IS_PHONE = False

pygame.display.set_caption("Космический защитник - 10 уровней!")

# Цвета
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
RED = (255, 0, 0)
GREEN = (0, 255, 0)
BLUE = (0, 120, 255)
YELLOW = (255, 255, 0)
PURPLE = (128, 0, 128)
GRAY = (100, 100, 100)
LIGHT_BLUE = (100, 150, 255)
ORANGE = (255, 165, 0)
CYAN = (0, 255, 255)
PINK = (255, 105, 180)
DARK_PURPLE = (50, 0, 50)
NEON_GREEN = (0, 255, 100)
NEON_PURPLE = (200, 0, 255)

# Цветовые схемы для фона (10 уровней)
BACKGROUND_SCHEMES = [
    # Уровень 1 - Синий космос
    {
        'bg_color': (10, 10, 40),
        'star_colors': [(255, 255, 255), (200, 200, 255), (170, 170, 255)],
        'player_color': BLUE,
        'enemy_color': RED,
        'name': "Синяя туманность"
    },
    # Уровень 2 - Зеленая туманность
    {
        'bg_color': (10, 40, 10),
        'star_colors': [(200, 255, 200), (150, 255, 150), (100, 255, 100)],
        'player_color': GREEN,
        'enemy_color': PURPLE,
        'name': "Зеленая туманность"
    },
    # Уровень 3 - Фиолетовая галактика
    {
        'bg_color': (40, 10, 40),
        'star_colors': [(255, 200, 255), (255, 150, 255), (255, 100, 255)],
        'player_color': PURPLE,
        'enemy_color': CYAN,
        'name': "Фиолетовая галактика"
    },
    # Уровень 4 - Оранжевая туманность
    {
        'bg_color': (40, 20, 10),
        'star_colors': [(255, 200, 150), (255, 180, 100), (255, 160, 80)],
        'player_color': ORANGE,
        'enemy_color': BLUE,
        'name': "Оранжевая туманность"
    },
    # Уровень 5 - Розовый космос
    {
        'bg_color': (40, 10, 20),
        'star_colors': [(255, 150, 200), (255, 120, 180), (255, 100, 160)],
        'player_color': PINK,
        'enemy_color': YELLOW,
        'name': "Розовый космос"
    },
    # Уровень 6 - Голубая галактика
    {
        'bg_color': (10, 20, 40),
        'star_colors': [(150, 200, 255), (100, 180, 255), (80, 160, 255)],
        'player_color': CYAN,
        'enemy_color': ORANGE,
        'name': "Голубая галактика"
    },
    # Уровень 7 - Желтая туманность
    {
        'bg_color': (40, 40, 10),
        'star_colors': [(255, 255, 150), (255, 255, 100), (255, 255, 80)],
        'player_color': YELLOW,
        'enemy_color': PINK,
        'name': "Желтая туманность"
    },
    # Уровень 8 - Красный космос
    {
        'bg_color': (40, 10, 10),
        'star_colors': [(255, 150, 150), (255, 120, 120), (255, 100, 100)],
        'player_color': RED,
        'enemy_color': GREEN,
        'name': "Красный космос"
    },
    # Уровень 9 - Бирюзовая галактика
    {
        'bg_color': (10, 40, 40),
        'star_colors': [(150, 255, 255), (100, 255, 255), (80, 255, 255)],
        'player_color': (0, 200, 200),
        'enemy_color': (255, 100, 0),
        'name': "Бирюзовая галактика"
    },
    # Уровень 10 - БОСС - Тёмный космос с свечением
    {
        'bg_color': (0, 0, 0),
        'star_colors': [(100, 255, 100), (150, 0, 255), (200, 0, 150)],
        'player_color': NEON_GREEN,
        'enemy_color': (200, 0, 0),
        'name': "ЛОГОВО БОССА",
        'is_boss_level': True
    }
]

# Текущая цветовая схема и уровень
current_scheme = 0
current_level = 1
boss = None

# Лазер босса
class BossLaser:
    def __init__(self, x, y):
        self.width = WIDTH * 0.8
        self.height = 15
        self.x = x - self.width // 2
        self.y = y
        self.speed = 8
        self.color = NEON_GREEN
        self.alpha = 180
        self.active = True
        self.timer = 90  # Время существования лазера

    def update(self):
        self.timer -= 1
        if self.timer <= 0:
            self.active = False
        self.y += self.speed
        return self.y > HEIGHT or not self.active

    def draw(self, surface):
        # Рисуем основную часть лазера
        pygame.draw.rect(surface, self.color, (self.x, self.y, self.width, self.height), border_radius=5)
        
        # Рисуем свечение
        for i in range(1, 4):
            size = self.height + i * 3
            alpha = max(0, self.alpha - i * 40)
            glow_surface = pygame.Surface((self.width, size), pygame.SRCALPHA)
            pygame.draw.rect(glow_surface, (*self.color, alpha), 
                            (0, 0, self.width, size), border_radius=5)
            surface.blit(glow_surface, (self.x, self.y - i))

    def check_collision(self, player):
        if (player.x < self.x + self.width and
            player.x + player.width > self.x and
            player.y < self.y + self.height and
            player.y + player.height > self.y):
            return True
        return False

# Босс
class Boss:
    def __init__(self):
        self.width = int(WIDTH * 0.3)
        self.height = self.width
        self.x = WIDTH // 2 - self.width // 2
        self.y = -self.height
        self.speed = 2
        self.health = 100
        self.max_health = 100
        self.color = (200, 0, 0)  # Красный куб
        self.gem_color = NEON_GREEN  # Зеленый камень
        self.shoot_timer = 0
        self.shoot_delay = 120  # Задержка между выстрелами
        self.lasers = []
        self.movement_timer = 0
        self.movement_direction = 1
        self.entered = False

    def update(self):
        # Движение босса при появлении
        if not self.entered:
            self.y += self.speed
            if self.y >= HEIGHT * 0.1:
                self.entered = True
                self.y = HEIGHT * 0.1
        else:
            # Движение босса после появления
            self.movement_timer += 1
            if self.movement_timer > 60:
                self.movement_timer = 0
                self.movement_direction *= -1
            
            self.x += self.movement_direction * 2
            if self.x < 0:
                self.x = 0
                self.movement_direction *= -1
            if self.x > WIDTH - self.width:
                self.x = WIDTH - self.width
                self.movement_direction *= -1

        # Стрельба
        self.shoot_timer += 1
        if self.shoot_timer >= self.shoot_delay and self.entered:
            self.shoot_timer = 0
            self.lasers.append(BossLaser(self.x + self.width // 2, self.y + self.height))

        # Обновление лазеров
        for laser in self.lasers[:]:
            if laser.update():
                self.lasers.remove(laser)

    def draw(self):
        # Рисуем красный куб
        pygame.draw.rect(screen, self.color, (self.x, self.y, self.width, self.height))
        
        # Рисуем зеленый камень во лбу
        gem_size = self.width // 5
        gem_x = self.x + self.width // 2 - gem_size // 2
        gem_y = self.y + self.height // 4
        pygame.draw.rect(screen, self.gem_color, (gem_x, gem_y, gem_size, gem_size))
        
        # Рисуем здоровье босса
        if self.entered:
            health_width = self.width
            health_height = 8
            health_x = self.x
            health_y = self.y - 15
            
            # Фон здоровья
            pygame.draw.rect(screen, (100, 100, 100), (health_x, health_y, health_width, health_height))
            # Текущее здоровье
            health_percent = self.health / self.max_health
            pygame.draw.rect(screen, GREEN, (health_x, health_y, health_width * health_percent, health_height))

    def check_hit(self, bullet):
        if (bullet.x < self.x + self.width and
            bullet.x + bullet.width > self.x and
            bullet.y < self.y + self.height and
            bullet.y + bullet.height > self.y):
            self.health -= 2
            return True
        return False

# Кнопка для меню и паузы
class Button:
    def __init__(self, x, y, width, height, text, color, hover_color):
        self.rect = pygame.Rect(x, y, width, height)
        self.text = text
        self.color = color
        self.hover_color = hover_color
        self.current_color = color
        self.font = pygame.font.SysFont(None, int(WIDTH * 0.04))
        
    def draw(self):
        pygame.draw.rect(screen, self.current_color, self.rect, border_radius=10)
        pygame.draw.rect(screen, WHITE, self.rect, 2, border_radius=10)
        
        text_surf = self.font.render(self.text, True, WHITE)
        text_rect = text_surf.get_rect(center=self.rect.center)
        screen.blit(text_surf, text_rect)
        
    def check_hover(self, pos):
        if self.rect.collidepoint(pos):
            self.current_color = self.hover_color
            return True
        else:
            self.current_color = self.color
            return False
            
    def is_clicked(self, pos, click):
        return self.rect.collidepoint(pos) and click

# Игрок
class Player:
    def __init__(self):
        self.width = int(WIDTH * 0.08)
        self.height = int(self.width * 0.8)
        self.x = WIDTH // 2 - self.width // 2
        self.y = HEIGHT - self.height - int(HEIGHT * 0.1)
        self.speed = 8
        self.color = BACKGROUND_SCHEMES[current_scheme]['player_color']
        self.shoot_delay = 250
        self.last_shot = pygame.time.get_ticks()
        self.lives = 3
        self.max_lives = 3

    def update_color(self):
        self.color = BACKGROUND_SCHEMES[current_scheme]['player_color']

    def draw(self):
        # Рисуем корабль игрока (треугольник)
        pygame.draw.polygon(screen, self.color, [
            (self.x + self.width // 2, self.y),
            (self.x, self.y + self.height),
            (self.x + self.width, self.y + self.height)
        ])
        
        # Рисуем "двигатель"
        pygame.draw.polygon(screen, YELLOW, [
            (self.x + self.width // 2 - 5, self.y + self.height),
            (self.x + self.width // 2, self.y + self.height + 8),
            (self.x + self.width // 2 + 5, self.y + self.height)
        ])

    def move(self, x_pos):
        self.x = x_pos - self.width // 2
        if self.x < 0:
            self.x = 0
        if self.x > WIDTH - self.width:
            self.x = WIDTH - self.width

    def shoot(self):
        now = pygame.time.get_ticks()
        if now - self.last_shot > self.shoot_delay:
            self.last_shot = now
            return [
                Bullet(self.x + self.width // 4, self.y),
                Bullet(self.x + 3 * self.width // 4 - 2, self.y)
            ]
        return []

# Пуля
class Bullet:
    def __init__(self, x, y):
        self.width = int(WIDTH * 0.01)
        self.height = int(HEIGHT * 0.03)
        self.x = x
        self.y = y
        self.speed = int(HEIGHT * 0.02)
        self.color = GREEN

    def update(self):
        self.y -= self.speed
        return self.y < 0

    def draw(self):
        pygame.draw.rect(screen, self.color, (self.x, self.y, self.width, self.height))

# Враг
class Enemy:
    def __init__(self):
        self.width = int(WIDTH * 0.07)
        self.height = self.width
        self.x = random.randint(10, WIDTH - self.width - 10)
        self.y = random.randint(-100, -50)
        self.speed = random.randint(3, 6)
        self.color = BACKGROUND_SCHEMES[current_scheme]['enemy_color']
        self.value = 15

    def update_color(self):
        self.color = BACKGROUND_SCHEMES[current_scheme]['enemy_color']

    def update(self):
        self.y += self.speed
        return self.y > HEIGHT

    def draw(self):
        pygame.draw.polygon(screen, self.color, [
            (self.x + self.width // 2, self.y),
            (self.x + self.width, self.y + self.height // 2),
            (self.x + self.width // 2, self.y + self.height),
            (self.x, self.y + self.height // 2)
        ])

# Функция для отрисовки фона босса
def draw_boss_background():
    # Черный фон
    screen.fill(BLACK)
    
    # Фиолетово-зеленые звезды
    for _ in range(100):
        x = random.randint(0, WIDTH)
        y = random.randint(0, HEIGHT)
        size = random.randint(1, 3)
        color = random.choice([NEON_GREEN, NEON_PURPLE])
        pygame.draw.circle(screen, color, (x, y), size)

# Меню игры
def show_menu():
    global current_scheme, current_level, boss
    current_scheme = 0
    current_level = 1
    boss = None
    
    title_font = pygame.font.SysFont(None, int(WIDTH * 0.08))
    title_text = title_font.render("Spacex War5", True, LIGHT_BLUE)
    subtitle_font = pygame.font.SysFont(None, int(WIDTH * 0.05))
    subtitle_text = subtitle_font.render("10 УРОВНЕЙ С БОССОМ!", True, NEON_GREEN)
    
    button_width = int(WIDTH * 0.4)
    button_height = int(HEIGHT * 0.08)
    
    start_button = Button(WIDTH//2 - button_width//2, HEIGHT//2 - button_height, button_width, button_height, "ИГРАТЬ", GREEN, (0, 200, 0))
    quit_button = Button(WIDTH//2 - button_width//2, HEIGHT//2 + button_height//2, button_width, button_height, "ВЫХОД", RED, (200, 0, 0))
    
    stars = []
    for _ in range(150):
        color = random.choice(BACKGROUND_SCHEMES[0]['star_colors'])
        stars.append([
            random.randint(0, WIDTH), 
            random.randint(0, HEIGHT), 
            random.randint(1, 3),
            color
        ])
    
    while True:
        mouse_pos = pygame.mouse.get_pos()
        mouse_click = False
        
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.MOUSEBUTTONDOWN:
                mouse_click = True
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    pygame.quit()
                    sys.exit()
        
        for star in stars:
            star[1] += star[2]
            if star[1] > HEIGHT:
                star[0] = random.randint(0, WIDTH)
                star[1] = 0
                star[2] = random.randint(1, 3)
                star[3] = random.choice(BACKGROUND_SCHEMES[0]['star_colors'])
        
        screen.fill(BACKGROUND_SCHEMES[0]['bg_color'])
        
        for x, y, size, color in stars:
            pygame.draw.circle(screen, color, (x, y), size)
        
        screen.blit(title_text, (WIDTH//2 - title_text.get_width()//2, HEIGHT//4))
        screen.blit(subtitle_text, (WIDTH//2 - subtitle_text.get_width()//2, HEIGHT//4 + 80))
        
        start_button.check_hover(mouse_pos)
        quit_button.check_hover(mouse_pos)
        
        start_button.draw()
        quit_button.draw()
        
        if start_button.is_clicked(mouse_pos, mouse_click):
            return True
        if quit_button.is_clicked(mouse_pos, mouse_click):
            pygame.quit()
            sys.exit()
        
        pygame.display.flip()
        pygame.time.Clock().tick(60)

# Экран перехода между уровнями
def show_level_transition(level):
    global current_scheme
    
    current_scheme = level - 1
    scheme = BACKGROUND_SCHEMES[current_scheme]
    
    font_large = pygame.font.SysFont(None, int(WIDTH * 0.1))
    font_medium = pygame.font.SysFont(None, int(WIDTH * 0.06))
    font_small = pygame.font.SysFont(None, int(WIDTH * 0.04))
    
    level_text = font_large.render(f"УРОВЕНЬ {level}", True, WHITE)
    name_text = font_medium.render(scheme['name'], True, scheme['player_color'])
    instruction_text = font_small.render("Коснитесь экрана чтобы продолжить", True, GREEN)
    
    if level == 10:
        boss_text = font_medium.render("ВНИМАНИЕ: БОСС!", True, RED)
    
    # Анимация перехода
    for alpha in range(0, 255, 5):
        screen.fill(scheme['bg_color'])
        
        # Полупрозрачный черный overlay
        overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, alpha))
        screen.blit(overlay, (0, 0))
        
        screen.blit(level_text, (WIDTH//2 - level_text.get_width()//2, HEIGHT//2 - 100))
        screen.blit(name_text, (WIDTH//2 - name_text.get_width()//2, HEIGHT//2))
        
        if level == 10:
            screen.blit(boss_text, (WIDTH//2 - boss_text.get_width()//2, HEIGHT//2 + 60))
        else:
            screen.blit(instruction_text, (WIDTH//2 - instruction_text.get_width()//2, HEIGHT//2 + 60))
        
        pygame.display.flip()
        pygame.time.delay(30)
    
    waiting = True
    while waiting:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.MOUSEBUTTONDOWN:
                waiting = False
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    pygame.quit()
                    sys.exit()

# Пауза с сенсорными кнопки
def show_pause():
    button_width = int(WIDTH * 0.4)
    button_height = int(HEIGHT * 0.08)
    
    resume_button = Button(WIDTH//2 - button_width//2, HEIGHT//2 - button_height, button_width, button_height, "ПРОДОЛЖИТЬ", GREEN, (0, 200, 0))
    menu_button = Button(WIDTH//2 - button_width//2, HEIGHT//2 + button_height//2, button_width, button_height, "В МЕНЮ", BLUE, (0, 100, 200))
    
    font = pygame.font.SysFont(None, int(WIDTH * 0.08))
    text = font.render("ПАУЗА", True, YELLOW)
    
    paused = True
    while paused:
        mouse_pos = pygame.mouse.get_pos()
        mouse_click = False
        
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.MOUSEBUTTONDOWN:
                mouse_click = True
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    pygame.quit()
                    sys.exit()
        
        screen.fill(BACKGROUND_SCHEMES[current_scheme]['bg_color'])
        screen.blit(text, (WIDTH//2 - text.get_width()//2, HEIGHT//3))
        
        resume_button.check_hover(mouse_pos)
        menu_button.check_hover(mouse_pos)
        
        resume_button.draw()
        menu_button.draw()
        
        if resume_button.is_clicked(mouse_pos, mouse_click):
            paused = False
            return True
        if menu_button.is_clicked(mouse_pos, mouse_click):
            paused = False
            return False
        
        pygame.display.flip()
        pygame.time.Clock().tick(30)

# Основная функция игры
def game():
    global current_scheme, current_level, boss
    
    player = Player()
    bullets = []
    enemies = []
    score = 0
    enemy_spawn_timer = 0
    game_over = False
    level_complete = False
    level_score_target = 1000  # 1000 очков для перехода на следующий уровень
    
    # Показываем экран перехода на текущий уровень
    show_level_transition(current_level)
    
    # На 10 уровне восстанавливаем жизни и создаем босса
    if current_level == 10:
        player.lives = player.max_lives
        boss = Boss()
    
    # Создаем кнопки паузы и меню
    button_width = int(WIDTH * 0.15)
    button_height = int(HEIGHT * 0.05)
    
    pause_button = Button(WIDTH - button_width - 10, 10, button_width, button_height, "Пауза", GRAY, (150, 150, 150))
    menu_button = Button(10, 10, button_width, button_height, "Меню", GRAY, (150, 150, 150))
    
    clock = pygame.time.Clock()
    font = pygame.font.SysFont(None, int(WIDTH * 0.04))
    
    bg_stars = []
    for _ in range(200):
        color = random.choice(BACKGROUND_SCHEMES[current_scheme]['star_colors'])
        bg_stars.append([
            random.randint(0, WIDTH), 
            random.randint(0, HEIGHT), 
            random.randint(1, 3),
            color
        ])
    
    while not game_over and not level_complete:
        mouse_pos = pygame.mouse.get_pos()
        mouse_click = False
        touch_pos = None
        
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.MOUSEBUTTONDOWN:
                mouse_click = True
                touch_pos = event.pos
            if event.type == pygame.MOUSEMOTION and pygame.mouse.get_pressed()[0]:
                touch_pos = event.pos
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    return
        
        # Проверяем завершение уровня (кроме 10 уровня - там босс)
        if current_level < 10 and score >= level_score_target:
            level_complete = True
            break
        
        if touch_pos and touch_pos[1] > HEIGHT * 0.15 and touch_pos[1] < HEIGHT * 0.85:
            player.move(touch_pos[0])
        
        pause_button.check_hover(mouse_pos)
        menu_button.check_hover(mouse_pos)
        
        if pause_button.is_clicked(mouse_pos, mouse_click):
            if not show_pause():
                return
        if menu_button.is_clicked(mouse_pos, mouse_click):
            return
        
        new_bullets = player.shoot()
        bullets.extend(new_bullets)
        
        # На 10 уровне управляем боссом вместо врагов
        if current_level == 10:
            if boss:
                boss.update()
                # Проверяем столкновения с лазерами босса
                for laser in boss.lasers[:]:
                    if laser.check_collision(player):
                        player.lives -= 1
                        boss.lasers.remove(laser)
                        if player.lives <= 0:
                            game_over = True
        else:
            # Обычные враги для уровней 1-9
            enemy_spawn_timer += 1
            if enemy_spawn_timer >= max(20, 35 - current_level * 2):
                enemies.append(Enemy())
                enemy_spawn_timer = 0
        
        # Обновление фоновых звезд
        for star in bg_stars:
            star[1] += star[2]
            if star[1] > HEIGHT:
                star[0] = random.randint(0, WIDTH)
                star[1] = 0
                star[2] = random.randint(1, 3)
                star[3] = random.choice(BACKGROUND_SCHEMES[current_scheme]['star_colors'])
        
        for bullet in bullets[:]:
            if bullet.update():
                bullets.remove(bullet)
        
        # Обработка для уровней 1-9
        if current_level < 10:
            for enemy in enemies[:]:
                if enemy.update():
                    enemies.remove(enemy)
                    score = max(0, score - 5)
                
                for bullet in bullets[:]:
                    if (bullet.x < enemy.x + enemy.width and
                        bullet.x + bullet.width > enemy.x and
                        bullet.y < enemy.y + enemy.height and
                        bullet.y + bullet.height > enemy.y):
                        enemies.remove(enemy)
                        bullets.remove(bullet)
                        score += enemy.value
                        break
                
                if (player.x < enemy.x + enemy.width and
                    player.x + player.width > enemy.x and
                    player.y < enemy.y + enemy.height and
                    player.y + player.height > enemy.y):
                    player.lives -= 1
                    enemies.remove(enemy)
                    if player.lives <= 0:
                        game_over = True
        
        # Обработка для уровня 10 (босс)
        if current_level == 10 and boss and boss.entered:
            for bullet in bullets[:]:
                if boss.check_hit(bullet):
                    bullets.remove(bullet)
                    score += 10
                    if boss.health <= 0:
                        level_complete = True
                        score += 1000
                        break
        
        # Отрисовка
        if current_level == 10:
            draw_boss_background()
        else:
            screen.fill(BACKGROUND_SCHEMES[current_scheme]['bg_color'])
        
        for x, y, size, color in bg_stars:
            pygame.draw.circle(screen, color, (x, y), size)
        
        player.draw()
        
        for bullet in bullets:
            bullet.draw()
        
        if current_level < 10:
            for enemy in enemies:
                enemy.draw()
        elif current_level == 10 and boss:
            boss.draw()
            for laser in boss.lasers:
                laser.draw(screen)
        
        # Отображаем информацию
        score_text = font.render(f"Счет: {score}", True, WHITE)
        lives_text = font.render(f"Жизни: {player.lives}", True, GREEN)
        level_text = font.render(f"Уровень: {current_level}", True, YELLOW)
        
        screen.blit(score_text, (WIDTH//2 - score_text.get_width()//2, 20))
        screen.blit(lives_text, (WIDTH//2 - lives_text.get_width()//2, 60))
        screen.blit(level_text, (WIDTH//2 - level_text.get_width()//2, 100))
        
        # Для уровня 10 отображаем здоровье босса
        if current_level == 10 and boss and boss.entered:
            boss_health_text = font.render(f"Босс: {boss.health}%", True, RED)
            screen.blit(boss_health_text, (WIDTH//2 - boss_health_text.get_width()//2, 140))
        
        pause_button.draw()
        menu_button.draw()
        
        pygame.display.flip()
        clock.tick(60)
    
    if level_complete:
        if current_level < 10:
            current_level += 1
            game()  # Переходим на следующий уровень
        else:
            show_victory(score)
    elif game_over:
        show_game_over(score)

# Экран победы
def show_victory(score):
    victory_font = pygame.font.SysFont(None, int(WIDTH * 0.1))
    victory_text = victory_font.render("ПОБЕДА!", True, NEON_GREEN)
    
    score_font = pygame.font.SysFont(None, int(WIDTH * 0.06))
    score_text = score_font.render(f"Финальный счет: {score}", True, WHITE)
    
    instruction_font = pygame.font.SysFont(None, int(WIDTH * 0.04))
    instruction_text = instruction_font.render("Коснитесь экрана", True, YELLOW)
    
    screen.fill(BLACK)
    screen.blit(victory_text, (WIDTH//2 - victory_text.get_width()//2, HEIGHT//2 - 100))
    screen.blit(score_text, (WIDTH//2 - score_text.get_width()//2, HEIGHT//2))
    screen.blit(instruction_text, (WIDTH//2 - instruction_text.get_width()//2, HEIGHT//2 + 80))
    pygame.display.flip()
    
    waiting = True
    while waiting:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.MOUSEBUTTONDOWN:
                waiting = False

# Экран завершения игры
def show_game_over(score):
    game_over_font = pygame.font.SysFont(None, int(WIDTH * 0.08))
    game_over_text = game_over_font.render("ИГРА ОКОНЧЕНА", True, RED)
    
    score_font = pygame.font.SysFont(None, int(WIDTH * 0.06))
    score_text = score_font.render(f"Счет: {score}", True, WHITE)
    
    level_font = pygame.font.SysFont(None, int(WIDTH * 0.05))
    level_text = level_font.render(f"Достигнут уровень: {current_level}", True, YELLOW)
    
    instruction_font = pygame.font.SysFont(None, int(WIDTH * 0.04))
    instruction_text = instruction_font.render("Коснитесь экрана", True, GREEN)
    
    screen.fill(BACKGROUND_SCHEMES[current_scheme]['bg_color'])
    screen.blit(game_over_text, (WIDTH//2 - game_over_text.get_width()//2, HEIGHT//2 - 120))
    screen.blit(score_text, (WIDTH//2 - score_text.get_width()//2, HEIGHT//2 - 60))
    screen.blit(level_text, (WIDTH//2 - level_text.get_width()//2, HEIGHT//2))
    screen.blit(instruction_text, (WIDTH//2 - instruction_text.get_width()//2, HEIGHT//2 + 60))
    pygame.display.flip()
    
    waiting = True
    while waiting:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.MOUSEBUTTONDOWN:
                waiting = False

# Главная функция
def main():
    while True:
        if show_menu():
            game()

# Запускаем игру
if __name__ == "__main__":
    main()