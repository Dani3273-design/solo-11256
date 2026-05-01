import pygame
import threading
from .gem import GemBoard, GEM_TYPES

class GameControl:
    def __init__(self, ui):
        self.ui = ui
        self.board = GemBoard()
        self.game_state = 'menu'
        self.selected_gem = None
        self.pending_swap = None
        self.time_left = 20
        self.is_paused = False
        self.timer_thread = None
        self.timer_running = False
        self.lock = threading.Lock()
    
    def start_game(self):
        self.board.initialize_board()
        self.game_state = 'playing'
        self.selected_gem = None
        self.pending_swap = None
        self.time_left = 20
        self.is_paused = False
        self.start_timer()
    
    def start_timer(self):
        self.timer_running = True
        self.timer_thread = threading.Thread(target=self._timer_loop, daemon=True)
        self.timer_thread.start()
    
    def _timer_loop(self):
        while self.timer_running and self.game_state == 'playing':
            if not self.is_paused:
                pygame.time.wait(1000)
                with self.lock:
                    if self.time_left > 0:
                        self.time_left -= 1
                    else:
                        self.timer_running = False
                        self.game_state = 'gameover'
            else:
                pygame.time.wait(100)
    
    def stop_timer(self):
        self.timer_running = False
        if self.timer_thread:
            self.timer_thread.join(timeout=2)
            self.timer_thread = None
    
    def toggle_pause(self):
        if self.game_state == 'playing':
            self.is_paused = not self.is_paused
    
    def resume_game(self):
        if self.is_paused:
            self.is_paused = False
    
    def handle_click(self, mouse_x, mouse_y):
        if self.game_state == 'menu':
            if self.ui.is_start_button_clicked(mouse_x, mouse_y):
                self.start_game()
        
        elif self.game_state == 'playing':
            if self.is_paused:
                self.resume_game()
                return
            
            if self.ui.is_pause_button_clicked(mouse_x, mouse_y):
                self.toggle_pause()
                return
            
            if (self.board.is_swapping or self.board.is_dropping or 
                self.board.is_checking or self.board.has_any_moving()):
                return
            
            clicked_gem = self.board.select_gem(mouse_x, mouse_y)
            
            if clicked_gem:
                if self.selected_gem is None:
                    self.selected_gem = clicked_gem
                    self.board.selected_gem = clicked_gem
                else:
                    if self.selected_gem == clicked_gem:
                        self.selected_gem = None
                        self.board.selected_gem = None
                    elif self.board.are_adjacent(self.selected_gem, clicked_gem):
                        self._perform_swap(self.selected_gem, clicked_gem)
                        self.selected_gem = None
                        self.board.selected_gem = None
                    else:
                        self.selected_gem = clicked_gem
                        self.board.selected_gem = clicked_gem
        
        elif self.game_state == 'gameover':
            if self.ui.is_restart_button_clicked(mouse_x, mouse_y):
                self.start_game()
    
    def _perform_swap(self, gem1, gem2):
        row1, col1 = gem1.row, gem1.col
        row2, col2 = gem2.row, gem2.col
        
        self.board.swap_gems(gem1, gem2)
        
        self._check_after_swap(gem1, gem2, row1, col1, row2, col2)
    
    def _check_after_swap(self, gem1, gem2, original_row1, original_col1, 
                          original_row2, original_col2):
        def check_task():
            while self.board.has_any_moving():
                pygame.time.wait(50)
            
            matches = self.board.check_for_matches()
            
            if matches:
                self._process_matches()
            else:
                while self.board.has_any_moving():
                    pygame.time.wait(50)
                self.board.swap_gems(gem1, gem2)
                self.board.swap_count -= 1
        
        thread = threading.Thread(target=check_task, daemon=True)
        thread.start()
    
    def _process_matches(self):
        def process_task():
            while True:
                while self.board.has_any_moving():
                    pygame.time.wait(50)
                
                matches = self.board.check_for_matches()
                if not matches:
                    if not self.board.check_playable():
                        self.board.initialize_board()
                    break
                
                self.board.remove_matched_gems(matches)
                pygame.time.wait(200)
                
                self.board.drop_gems()
                pygame.time.wait(300)
                
                while self.board.has_any_moving():
                    pygame.time.wait(50)
        
        thread = threading.Thread(target=process_task, daemon=True)
        thread.start()
    
    def update(self):
        self.board.update_animations()
    
    def draw(self, surface):
        if self.game_state == 'menu':
            self.ui.draw_menu(surface)
        elif self.game_state == 'playing':
            self.ui.draw_game_playing(
                surface, 
                self.board, 
                self.time_left, 
                self.is_paused,
                self.board.score
            )
        elif self.game_state == 'gameover':
            self.ui.draw_game_over(
                surface,
                self.board.score,
                self.board.gem_counts,
                self.board.swap_count
            )
    
    def get_score(self):
        return self.board.score
    
    def get_gem_counts(self):
        return self.board.gem_counts.copy()
    
    def get_swap_count(self):
        return self.board.swap_count
    
    def get_time_left(self):
        return self.time_left
    
    def get_game_state(self):
        return self.game_state
    
    def cleanup(self):
        self.stop_timer()
