import pygame
import abc

pygame.init()
import random
import os

# Инициализация микшера для музыки
pygame.mixer.init()

# Все глобальные переменные
FPS = 60
MARGIN = 2
selected = None
swaps = 0
BACKGROUND = (0, 0, 0)
tiles = []
origin_image = []
fixed_positions = []  # Список индексов фиксированных (правильных) кусочков
TILE_WIDTH = 0
TILE_HEIGHT = 0

# Настройки сложности - теперь ROWS и COLS независимы
DIFFICULTY_SETTINGS = {
    'easy': {'rows': 3, 'cols': 5, 'screen_width': 1200, 'screen_height': 800, 'pre_solved': 3},
    'medium': {'rows': 4, 'cols': 6, 'screen_width': 1400, 'screen_height': 800, 'pre_solved': 4},
    'hard': {'rows': 5, 'cols': 7, 'screen_width': 1600, 'screen_height': 800, 'pre_solved': 5}
}

current_difficulty = 'medium'
ROWS = DIFFICULTY_SETTINGS[current_difficulty]['rows']
COLS = DIFFICULTY_SETTINGS[current_difficulty]['cols']
SCREEN_WIDTH = DIFFICULTY_SETTINGS[current_difficulty]['screen_width']
SCREEN_HEIGHT = DIFFICULTY_SETTINGS[current_difficulty]['screen_height']


# Загружаем фоновые изображения из папки resources
def load_background_images():
    bg_images = []
    resources_path = "resources"

    if os.path.exists(resources_path):
        # Загружаем обе картинки
        bg_files = ['poster.png', 'startimg1.png']
        for bg_file in bg_files:
            file_path = os.path.join(resources_path, bg_file)
            if os.path.exists(file_path):
                try:
                    img = pygame.image.load(file_path)
                    # Масштабируем под размер экрана
                    img = pygame.transform.scale(img, (SCREEN_WIDTH, SCREEN_HEIGHT))
                    bg_images.append(img)
                    print(f"Загружено фоновое изображение: {bg_file}")
                except pygame.error as e:
                    print(f"Ошибка загрузки {bg_file}: {e}")
            else:
                print(f"Файл не найден: {file_path}")
    else:
        print(f"Папка resources не найдена: {resources_path}")

    return bg_images


# Загружаем музыку из папки music
def load_music():
    music_files = []
    music_path = "music"

    if os.path.exists(music_path):
        try:
            # Получаем все аудиофайлы из папки music
            for file in os.listdir(music_path):
                if file.endswith(('.mp3', '.wav', '.ogg', '.mid', '.midi')):
                    file_path = os.path.join(music_path, file)
                    music_files.append(file_path)
                    print(f"Найден музыкальный файл: {file}")

            if not music_files:
                print("В папке music нет аудиофайлов (поддерживаются .mp3, .wav, .ogg, .mid)")
            else:
                print(f"Загружено {len(music_files)} музыкальных файлов")
        except Exception as e:
            print(f"Ошибка при загрузке музыки: {e}")
    else:
        print(f"Папка music не найдена: {music_path}")

    return music_files


# Функция для воспроизведения случайной музыки
def play_random_music(music_files):
    if music_files:
        try:
            # Останавливаем текущую музыку
            pygame.mixer.music.stop()
            # Выбираем случайный файл
            music_file = random.choice(music_files)
            # Загружаем и воспроизводим
            pygame.mixer.music.load(music_file)
            pygame.mixer.music.set_volume(0.5)  # Громкость 50%
            pygame.mixer.music.play(-1)  # -1 означает бесконечное повторение
            print(f"Играет музыка: {os.path.basename(music_file)}")
        except pygame.error as e:
            print(f"Ошибка воспроизведения музыки: {e}")


# Функция для остановки музыки
def stop_music():
    pygame.mixer.music.stop()


# Загружаем фоновые изображения
background_images = load_background_images()

# Загружаем музыку
music_files = load_music()


class State(abc.ABC):
    @abc.abstractmethod
    def handle_events(self, events):
        pass

    @abc.abstractmethod
    def update(self):
        pass

    @abc.abstractmethod
    def draw(self, screen):
        pass


class SplashScreen(State):
    def __init__(self):
        self.font = pygame.font.SysFont('Arial', 48)
        self.text = 'Пазл - собери картинку'
        self.surface = self.font.render(self.text, True, (255, 255, 255))
        self.timer = 0
        self.bg_index = 0  # Индекс фонового изображения
        self.bg_alpha = 128  # Прозрачность фона (0-255)

    def handle_events(self, events):
        for event in events:
            if event.type == pygame.QUIT:
                pygame.quit()
                exit()
            if event.type == pygame.KEYDOWN or event.type == pygame.MOUSEBUTTONDOWN:
                return MenuScreen()
        return self

    def update(self):
        self.timer += 1
        # Переключаем фоновое изображение каждые 2 секунды
        if self.timer % 120 == 0 and len(background_images) > 1:
            self.bg_index = (self.bg_index + 1) % len(background_images)

        if self.timer > 180:  # 3 секунды при 60 FPS
            return MenuScreen()
        return self

    def draw(self, screen):
        # Рисуем фоновое изображение
        if background_images:
            # Создаем полупрозрачную версию фонового изображения
            bg_surface = background_images[self.bg_index % len(background_images)].copy()
            bg_surface.set_alpha(self.bg_alpha)
            screen.blit(bg_surface, (0, 0))
        else:
            screen.fill(BACKGROUND)

        # Рисуем текст с тенью для лучшей читаемости
        shadow_surface = self.font.render(self.text, True, (0, 0, 0))
        shadow_rect = shadow_surface.get_rect()
        shadow_rect.center = (SCREEN_WIDTH // 2 + 2, SCREEN_HEIGHT // 2 + 2)
        screen.blit(shadow_surface, shadow_rect)

        rect = self.surface.get_rect()
        rect.center = (SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2)
        screen.blit(self.surface, rect)


class GameScreen(State):
    def __init__(self):
        self.init_puzzle()
        # Запускаем музыку при входе в игру
        play_random_music(music_files)

    def init_puzzle(self):
        global tiles, origin_image, swaps, selected, TILE_WIDTH, TILE_HEIGHT, ROWS, COLS, SCREEN_WIDTH, SCREEN_HEIGHT, fixed_positions

        pictures = os.listdir("pictures")
        if not pictures:
            print("Ошибка: папка 'pictures' пуста или не существует!")
            pygame.quit()
            exit()

        picture = random.choice(pictures)
        image = pygame.image.load('pictures/' + picture)

        # Вычисляем размеры плиток, чтобы заполнить доступное пространство
        available_width = SCREEN_WIDTH - 100
        available_height = SCREEN_HEIGHT - 150

        TILE_WIDTH = available_width // COLS
        TILE_HEIGHT = available_height // ROWS

        # Масштабируем изображение под размер всех плиток
        image = pygame.transform.scale(image, (TILE_WIDTH * COLS, TILE_HEIGHT * ROWS))
        image_width, image_height = image.get_size()

        tiles = []
        for i in range(ROWS):
            for j in range(COLS):
                rect = pygame.Rect(j * TILE_WIDTH, i * TILE_HEIGHT, TILE_WIDTH, TILE_HEIGHT)
                tile = image.subsurface(rect)
                tiles.append(tile)

        origin_image = tiles.copy()

        # Перемешиваем с частичной сборкой и запоминаем фиксированные позиции
        self.shuffle_with_pre_solved()

        selected = None
        swaps = 0

    def shuffle_with_pre_solved(self):
        """Перемешивает пазл, но оставляет несколько кусочков на своих местах и запоминает их"""
        global tiles, fixed_positions
        pre_solved = DIFFICULTY_SETTINGS[current_difficulty]['pre_solved']
        total_tiles = len(tiles)

        # Выбираем случайные позиции, которые останутся на месте
        fixed_positions = random.sample(range(total_tiles), min(pre_solved, total_tiles))

        # Создаем список индексов для перемешивания (только нефиксированные)
        indices_to_shuffle = [i for i in range(total_tiles) if i not in fixed_positions]

        # Получаем кусочки, которые нужно перемешать
        tiles_to_shuffle = [tiles[i] for i in indices_to_shuffle]
        random.shuffle(tiles_to_shuffle)

        # Собираем обратно, сохраняя фиксированные кусочки на своих местах
        new_tiles = tiles.copy()
        for i, idx in enumerate(indices_to_shuffle):
            new_tiles[idx] = tiles_to_shuffle[i]

        tiles = new_tiles

    def handle_events(self, events):
        global selected, swaps
        for event in events:
            if event.type == pygame.QUIT:
                pygame.quit()
                exit()
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    # Останавливаем музыку при выходе в меню
                    stop_music()
                    return MenuScreen()
                if event.key == pygame.K_r:  # Кнопка R для перезапуска
                    self.init_puzzle()
                    # Запускаем новую музыку при перезапуске
                    play_random_music(music_files)
                    return self
                if event.key == pygame.K_m:  # Кнопка M для включения/выключения музыки
                    if pygame.mixer.music.get_busy():
                        pygame.mixer.music.pause()
                    else:
                        pygame.mixer.music.unpause()
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                mouse_x, mouse_y = pygame.mouse.get_pos()
                for i in range(len(tiles)):
                    row = i // COLS
                    col = i % COLS
                    x = col * (TILE_WIDTH + MARGIN) + MARGIN + (SCREEN_WIDTH - (COLS * (TILE_WIDTH + MARGIN))) // 2
                    y = row * (TILE_HEIGHT + MARGIN) + MARGIN + 50
                    if x <= mouse_x <= x + TILE_WIDTH and y <= mouse_y <= y + TILE_HEIGHT:
                        # Проверяем, является ли кусочек фиксированным
                        if i in fixed_positions:
                            # Фиксированный кусочек - не выбираем и не двигаем
                            selected = None
                            return self

                        if selected is not None and selected != i:
                            # Проверяем, не фиксированный ли второй кусочек
                            if i in fixed_positions:
                                selected = None
                                return self

                            tiles[i], tiles[selected] = tiles[selected], tiles[i]
                            selected = None
                            swaps += 1
                        elif selected == i:
                            selected = None
                        else:
                            selected = i
        return self

    def update(self):
        pass

    def draw(self, screen):
        screen.fill(BACKGROUND)
        self.draw_tiles()
        self.draw_swaps()
        if self.is_game_complete():
            self.game_over(screen)

    def draw_tiles(self):
        offset_x = (SCREEN_WIDTH - (COLS * (TILE_WIDTH + MARGIN))) // 2
        offset_y = 50

        for i in range(len(tiles)):
            tile = tiles[i]
            row = i // COLS
            col = i % COLS
            x = col * (TILE_WIDTH + MARGIN) + MARGIN + offset_x
            y = row * (TILE_HEIGHT + MARGIN) + MARGIN + offset_y

            # Рисуем рамку для фиксированных кусочков
            if i in fixed_positions:
                # Зеленая рамка для замороженных кусочков
                pygame.draw.rect(screen, (0, 255, 0),
                                 (x - MARGIN, y - MARGIN, TILE_WIDTH + MARGIN * 2, TILE_HEIGHT + MARGIN * 2), 3)
            elif i == selected:
                # Желтая рамка для выбранного кусочка
                pygame.draw.rect(screen, (255, 255, 0),
                                 (x - MARGIN, y - MARGIN, TILE_WIDTH + MARGIN * 2, TILE_HEIGHT + MARGIN * 2), 3)

            screen.blit(tile, (x, y))

    def draw_swaps(self):
        font = pygame.font.SysFont('Arial', 32)
        text = font.render(f'Перестановок: {swaps}', True, (255, 255, 255))
        text_rect = text.get_rect()
        text_rect.center = (SCREEN_WIDTH // 2, SCREEN_HEIGHT - 40)
        screen.blit(text, text_rect)

    def is_game_complete(self):
        return tiles == origin_image

    def game_over(self, screen):
        # Останавливаем музыку при завершении игры
        stop_music()

        font = pygame.font.SysFont('Arial', 64)
        text = font.render('Ура! Картинка собрана!', True, (255, 255, 255))
        text_rect = text.get_rect()
        text_rect.center = (SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2)

        # Полупрозрачный фон
        s = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        s.set_alpha(128)
        s.fill((0, 0, 0))
        screen.blit(s, (0, 0))

        screen.blit(text, text_rect)


class DifficultScreen(State):
    def __init__(self):
        self.font = pygame.font.SysFont('Arial', 48)
        self.text = 'Выбор сложности'
        self.surface = self.font.render(self.text, True, (255, 255, 255))
        self.selected = 1  # Средняя сложность по умолчанию

    def handle_events(self, events):
        global current_difficulty, ROWS, COLS, SCREEN_WIDTH, SCREEN_HEIGHT

        for event in events:
            if event.type == pygame.QUIT:
                pygame.quit()
                exit()
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    return MenuScreen()
                if event.key == pygame.K_UP:
                    self.selected = max(0, self.selected - 1)
                if event.key == pygame.K_DOWN:
                    self.selected = min(2, self.selected + 1)
                if event.key == pygame.K_SPACE or event.key == pygame.K_RETURN:
                    difficulties = ['easy', 'medium', 'hard']
                    current_difficulty = difficulties[self.selected]
                    ROWS = DIFFICULTY_SETTINGS[current_difficulty]['rows']
                    COLS = DIFFICULTY_SETTINGS[current_difficulty]['cols']
                    SCREEN_WIDTH = DIFFICULTY_SETTINGS[current_difficulty]['screen_width']
                    SCREEN_HEIGHT = DIFFICULTY_SETTINGS[current_difficulty]['screen_height']
                    pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
                    return GameScreen()
        return self

    def update(self):
        pass

    def draw(self, screen):
        # Используем первое фоновое изображение для экрана выбора сложности
        if background_images:
            bg_surface = background_images[0].copy()
            bg_surface.set_alpha(100)
            screen.blit(bg_surface, (0, 0))
        else:
            screen.fill(BACKGROUND)

        # Заголовок
        title_rect = self.surface.get_rect()
        title_rect.center = (SCREEN_WIDTH // 2, 100)
        screen.blit(self.surface, title_rect)

        # Пункты сложности с описанием
        difficulties = [
            ('Легкая (3x5)', 'easy'),
            ('Средняя (4x6)', 'medium'),
            ('Сложная (5x7)', 'hard')
        ]
        font = pygame.font.SysFont('Arial', 36)

        for i, (name, _) in enumerate(difficulties):
            if i == self.selected:
                text_color = (255, 255, 0)
                bg_color = (100, 100, 100)
                border_width = 3
                item_font = pygame.font.SysFont('Arial', 40, bold=True)
            else:
                text_color = (255, 255, 255)
                bg_color = (50, 50, 50)
                border_width = 2
                item_font = pygame.font.SysFont('Arial', 36)

            item_surface = item_font.render(name, True, text_color)
            item_rect = item_surface.get_rect()
            item_rect.center = (SCREEN_WIDTH // 2, 250 + i * 80)

            # Рисуем фон
            pygame.draw.rect(screen, bg_color, item_rect.inflate(60, 30))
            pygame.draw.rect(screen, text_color, item_rect.inflate(60, 30), border_width)
            screen.blit(item_surface, item_rect)


class MenuScreen(State):
    def __init__(self):
        self.font = pygame.font.SysFont('Arial', 48)
        self.items = ['Играть', 'Выбор сложности', 'Выход']
        self.selected = 0
        self.bg_alpha = 150  # Прозрачность фона
        # Запускаем музыку при входе в главное меню
        if not pygame.mixer.music.get_busy():
            play_random_music(music_files)

    def handle_events(self, events):
        for event in events:
            if event.type == pygame.QUIT:
                pygame.quit()
                exit()
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_UP:
                    self.prev()
                if event.key == pygame.K_DOWN:
                    self.next()
                if event.key == pygame.K_SPACE or event.key == pygame.K_RETURN:
                    return self.process_item()
        return self

    def update(self):
        pass

    def draw(self, screen):
        # Рисуем фоновое изображение
        if background_images:
            # Используем второе изображение для главного меню (если есть), иначе первое
            bg_img = background_images[min(1, len(background_images) - 1)]
            bg_surface = bg_img.copy()
            bg_surface.set_alpha(self.bg_alpha)
            screen.blit(bg_surface, (0, 0))
        else:
            screen.fill(BACKGROUND)

        # Заголовок
        title_font = pygame.font.SysFont('Arial', 64, bold=True)
        title = title_font.render('ПАЗЛ', True, (255, 255, 255))
        title_rect = title.get_rect()
        title_rect.center = (SCREEN_WIDTH // 2, 100)

        # Тень для заголовка
        title_shadow = title_font.render('ПАЗЛ', True, (0, 0, 0))
        shadow_rect = title_shadow.get_rect()
        shadow_rect.center = (SCREEN_WIDTH // 2 + 2, 102)
        screen.blit(title_shadow, shadow_rect)
        screen.blit(title, title_rect)

        # Пункты меню
        for i, item in enumerate(self.items):
            if i == self.selected:
                text_color = (255, 255, 0)
                bg_color = (100, 100, 100)
                border_width = 3
                item_font = pygame.font.SysFont('Arial', 48, bold=True)
            else:
                text_color = (255, 255, 255)
                bg_color = (50, 50, 50)
                border_width = 2
                item_font = pygame.font.SysFont('Arial', 48)

            item_surface = item_font.render(item, True, text_color)
            item_rect = item_surface.get_rect()
            item_rect.center = (SCREEN_WIDTH // 2, 250 + i * 120)

            pygame.draw.rect(screen, bg_color, item_rect.inflate(60, 30))
            pygame.draw.rect(screen, text_color, item_rect.inflate(60, 30), border_width)
            screen.blit(item_surface, item_rect)

    def next(self):
        if self.selected < len(self.items) - 1:
            self.selected += 1

    def prev(self):
        if self.selected > 0:
            self.selected -= 1

    def process_item(self):
        if self.selected == 0:
            return GameScreen()
        if self.selected == 1:
            return DifficultScreen()
        if self.selected == 2:
            pygame.quit()
            exit()


# Инициализация
screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption('Пазл - собери картинку')
clock = pygame.time.Clock()

# Начальное состояние - заставка
current_state = SplashScreen()

# Запускаем музыку при запуске игры
play_random_music(music_files)

# Основной игровой цикл
running = True
while running:
    events = pygame.event.get()

    # Обработка событий через текущее состояние
    new_state = current_state.handle_events(events)
    if new_state is not None and new_state != current_state:
        current_state = new_state

    # Обновление и отрисовка
    result = current_state.update()
    if result is not None:
        current_state = result

    current_state.draw(screen)

    pygame.display.flip()
    clock.tick(FPS)

pygame.quit()