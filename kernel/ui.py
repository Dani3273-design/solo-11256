import pygame
import sys
from .gem import GEM_TYPES, GEM_COLORS, GRID_SIZE, GRID_OFFSET_X, GRID_OFFSET_Y, CELL_SIZE

SCREEN_WIDTH = 720
SCREEN_HEIGHT = 720
BACKGROUND_COLOR = (28, 28, 30)

GEM_NAMES = {
    'red': '红',
    'orange': '橙',
    'yellow': '黄',
    'green': '绿',
    'blue': '蓝'
}

class UI:
    def __init__(self):
        self.screen_width = SCREEN_WIDTH
        self.screen_height = SCREEN_HEIGHT
        self.font_large = None
        self.font_medium = None
        self.font_small = None
        self.start_button_rect = None
        self.pause_button_rect = None
        self.restart_button_rect = None
        
    def initialize(self):
        pygame.init()
        
        try:
            font_paths = [
                "/System/Library/Fonts/PingFang.ttc",
                "/System/Library/Fonts/STHeiti Light.ttc",
                "/System/Library/Fonts/Hiragino Sans GB.ttc",
                "/Library/Fonts/Songti.ttc"
            ]
            
            selected_font = None
            for font_path in font_paths:
                try:
                    test_font = pygame.font.Font(font_path, 24)
                    test_surface = test_font.render("测试", True, (255, 255, 255))
                    if test_surface:
                        selected_font = font_path
                        break
                except:
                    continue
            
            if selected_font:
                self.font_large = pygame.font.Font(selected_font, 48)
                self.font_medium = pygame.font.Font(selected_font, 32)
                self.font_small = pygame.font.Font(selected_font, 24)
            else:
                self.font_large = pygame.font.Font(None, 48)
                self.font_medium = pygame.font.Font(None, 32)
                self.font_small = pygame.font.Font(None, 24)
        except:
            self.font_large = pygame.font.Font(None, 48)
            self.font_medium = pygame.font.Font(None, 32)
            self.font_small = pygame.font.Font(None, 24)
        
        self.start_button_rect = pygame.Rect(
            self.screen_width // 2 - 100,
            self.screen_height // 2 + 50,
            200,
            60
        )
        
        self.pause_button_rect = pygame.Rect(
            self.screen_width - 100,
            15,
            80,
            50
        )
        
        self.restart_button_rect = pygame.Rect(
            self.screen_width // 2 - 100,
            self.screen_height - 100,
            200,
            60
        )
    
    def draw_button(self, surface, rect, text, is_hovered=False):
        button_color = (10, 132, 255) if not is_hovered else (0, 100, 200)
        pygame.draw.rect(surface, button_color, rect, border_radius=12)
        pygame.draw.rect(surface, (255, 255, 255), rect, 2, border_radius=12)
        
        text_surface = self.font_medium.render(text, True, (255, 255, 255))
        text_rect = text_surface.get_rect(center=rect.center)
        surface.blit(text_surface, text_rect)
    
    def draw_menu(self, surface):
        surface.fill(BACKGROUND_COLOR)
        
        title_surface = self.font_large.render("宝石消消乐", True, (255, 204, 0))
        title_rect = title_surface.get_rect(center=(self.screen_width // 2, 100))
        surface.blit(title_surface, title_rect)
        
        instructions = [
            "游戏玩法：",
            "1. 点击一个宝石选中，再点击相邻宝石交换位置",
            "2. 形成3个或以上同色宝石直线相连即可消除",
            "3. 消除3个记10分，每多1个加10分",
            "4. 在20秒内获得尽可能高的分数！"
        ]
        
        left_x = 120
        for i, instruction in enumerate(instructions):
            text_surface = self.font_small.render(instruction, True, (200, 200, 200))
            text_rect = text_surface.get_rect(topleft=(left_x, 200 + i * 35))
            surface.blit(text_surface, text_rect)
        
        self.draw_button(surface, self.start_button_rect, "开始游戏")
    
    def draw_game_playing(self, surface, board, time_left, is_paused, score):
        surface.fill(BACKGROUND_COLOR)
        
        grid_width = GRID_SIZE * CELL_SIZE
        grid_height = GRID_SIZE * CELL_SIZE
        grid_rect = pygame.Rect(
            GRID_OFFSET_X - 5,
            GRID_OFFSET_Y - 5,
            grid_width + 10,
            grid_height + 10
        )
        pygame.draw.rect(surface, (58, 58, 60), grid_rect, border_radius=12)
        
        for row in range(GRID_SIZE):
            for col in range(GRID_SIZE):
                cell_rect = pygame.Rect(
                    GRID_OFFSET_X + col * CELL_SIZE + 2,
                    GRID_OFFSET_Y + row * CELL_SIZE + 2,
                    CELL_SIZE - 4,
                    CELL_SIZE - 4
                )
                pygame.draw.rect(surface, (72, 72, 74), cell_rect, border_radius=8)
        
        board.draw(surface)
        
        top_bar_center_y = 40
        
        score_text = f"分数: {score}"
        score_surface = self.font_medium.render(score_text, True, (255, 255, 255))
        score_rect = score_surface.get_rect(midleft=(20, top_bar_center_y))
        surface.blit(score_surface, score_rect)
        
        time_color = (255, 69, 58) if time_left <= 5 else (52, 199, 89)
        time_text = f"时间: {time_left}秒"
        time_surface = self.font_medium.render(time_text, True, time_color)
        time_rect = time_surface.get_rect(center=(self.screen_width // 2, top_bar_center_y))
        surface.blit(time_surface, time_rect)
        
        self.draw_button(surface, self.pause_button_rect, "暂停")
        
        if is_paused:
            overlay = pygame.Surface((self.screen_width, self.screen_height), pygame.SRCALPHA)
            overlay.fill((0, 0, 0, 150))
            surface.blit(overlay, (0, 0))
            
            pause_text = "游戏已暂停"
            pause_surface = self.font_large.render(pause_text, True, (255, 255, 255))
            pause_rect = pause_surface.get_rect(center=(self.screen_width // 2, self.screen_height // 2))
            surface.blit(pause_surface, pause_rect)
            
            resume_text = "点击任意位置继续"
            resume_surface = self.font_medium.render(resume_text, True, (200, 200, 200))
            resume_rect = resume_surface.get_rect(center=(self.screen_width // 2, self.screen_height // 2 + 50))
            surface.blit(resume_surface, resume_rect)
    
    def draw_game_over(self, surface, score, gem_counts, swap_count):
        surface.fill(BACKGROUND_COLOR)
        
        title_surface = self.font_large.render("游戏结束", True, (255, 69, 58))
        title_rect = title_surface.get_rect(center=(self.screen_width // 2, 60))
        surface.blit(title_surface, title_rect)
        
        score_text = f"最终分数: {score}"
        score_surface = self.font_medium.render(score_text, True, (255, 204, 0))
        score_rect = score_surface.get_rect(center=(self.screen_width // 2, 130))
        surface.blit(score_surface, score_rect)
        
        stats_title = self.font_medium.render("游戏统计", True, (255, 255, 255))
        stats_title_rect = stats_title.get_rect(center=(self.screen_width // 2, 200))
        surface.blit(stats_title, stats_title_rect)
        
        swap_text = f"总交换次数: {swap_count}"
        swap_surface = self.font_small.render(swap_text, True, (200, 200, 200))
        swap_rect = swap_surface.get_rect(center=(self.screen_width // 2, 240))
        surface.blit(swap_surface, swap_rect)
        
        gems_title = self.font_medium.render("消除宝石统计", True, (255, 255, 255))
        gems_title_rect = gems_title.get_rect(center=(self.screen_width // 2, 300))
        surface.blit(gems_title, gems_title_rect)
        
        for i, gem_type in enumerate(GEM_TYPES):
            count = gem_counts.get(gem_type, 0)
            gem_text = f"{GEM_NAMES[gem_type]}色宝石: {count}个"
            
            gem_surface = self.font_small.render(gem_text, True, GEM_COLORS[gem_type])
            gem_rect = gem_surface.get_rect(center=(self.screen_width // 2, 340 + i * 35))
            surface.blit(gem_surface, gem_rect)
        
        self.draw_button(surface, self.restart_button_rect, "重新开始")
    
    def is_start_button_clicked(self, mouse_x, mouse_y):
        return self.start_button_rect.collidepoint(mouse_x, mouse_y)
    
    def is_pause_button_clicked(self, mouse_x, mouse_y):
        return self.pause_button_rect.collidepoint(mouse_x, mouse_y)
    
    def is_restart_button_clicked(self, mouse_x, mouse_y):
        return self.restart_button_rect.collidepoint(mouse_x, mouse_y)
    
    def get_screen_size(self):
        return (self.screen_width, self.screen_height)
