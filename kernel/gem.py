import random
import pygame
import threading

GEM_TYPES = ['red', 'orange', 'yellow', 'green', 'blue']
GEM_COLORS = {
    'red': (255, 69, 58),
    'orange': (255, 149, 0),
    'yellow': (255, 204, 0),
    'green': (52, 199, 89),
    'blue': (10, 132, 255)
}

GRID_SIZE = 8
GEM_SIZE = 60
CELL_SIZE = 70
GRID_OFFSET_X = 80
GRID_OFFSET_Y = 120

class Gem:
    def __init__(self, gem_type, row, col):
        self.gem_type = gem_type
        self.row = row
        self.col = col
        self.x = GRID_OFFSET_X + col * CELL_SIZE + (CELL_SIZE - GEM_SIZE) // 2
        self.y = GRID_OFFSET_Y + row * CELL_SIZE + (CELL_SIZE - GEM_SIZE) // 2
        self.target_x = self.x
        self.target_y = self.y
        self.is_moving = False
        self.is_being_swapped = False
    
    def update_position(self):
        if self.is_moving:
            moved = False
            if abs(self.x - self.target_x) > 2:
                self.x += (self.target_x - self.x) * 0.15
                moved = True
            else:
                self.x = self.target_x
            
            if abs(self.y - self.target_y) > 2:
                self.y += (self.target_y - self.y) * 0.15
                moved = True
            else:
                self.y = self.target_y
            
            if not moved:
                self.is_moving = False
    
    def set_target(self, target_x, target_y):
        self.target_x = target_x
        self.target_y = target_y
        self.is_moving = True
    
    def set_grid_position(self, row, col):
        self.row = row
        self.col = col
        self.set_target(
            GRID_OFFSET_X + col * CELL_SIZE + (CELL_SIZE - GEM_SIZE) // 2,
            GRID_OFFSET_Y + row * CELL_SIZE + (CELL_SIZE - GEM_SIZE) // 2
        )
    
    def draw(self, surface, is_selected=False):
        pygame.draw.circle(
            surface,
            GEM_COLORS[self.gem_type],
            (int(self.x + GEM_SIZE // 2), int(self.y + GEM_SIZE // 2)),
            GEM_SIZE // 2,
            0
        )
        pygame.draw.circle(
            surface,
            (255, 255, 255),
            (int(self.x + GEM_SIZE // 3), int(self.y + GEM_SIZE // 3)),
            GEM_SIZE // 6,
            0
        )
        if is_selected:
            pygame.draw.rect(
                surface,
                (255, 255, 255),
                (self.x - 3, self.y - 3, GEM_SIZE + 6, GEM_SIZE + 6),
                4,
                border_radius=8
            )

class GemBoard:
    def __init__(self):
        self.grid = [[None for _ in range(GRID_SIZE)] for _ in range(GRID_SIZE)]
        self.score = 0
        self.gem_counts = {gem_type: 0 for gem_type in GEM_TYPES}
        self.swap_count = 0
        self.selected_gem = None
        self.is_swapping = False
        self.is_dropping = False
        self.is_checking = False
        self.lock = threading.Lock()
    
    def initialize_board(self):
        self.grid = [[None for _ in range(GRID_SIZE)] for _ in range(GRID_SIZE)]
        self.score = 0
        self.gem_counts = {gem_type: 0 for gem_type in GEM_TYPES}
        self.swap_count = 0
        self.selected_gem = None
        self.is_swapping = False
        self.is_dropping = False
        self.is_checking = False
        
        for row in range(GRID_SIZE):
            for col in range(GRID_SIZE):
                gem_type = self._get_valid_gem_type(row, col)
                gem = Gem(gem_type, row, col)
                self.grid[row][col] = gem
    
    def _get_valid_gem_type(self, row, col):
        available_types = GEM_TYPES.copy()
        
        if col >= 2:
            if (self.grid[row][col-1] and self.grid[row][col-2] and
                self.grid[row][col-1].gem_type == self.grid[row][col-2].gem_type):
                if self.grid[row][col-1].gem_type in available_types:
                    available_types.remove(self.grid[row][col-1].gem_type)
        
        if row >= 2:
            if (self.grid[row-1][col] and self.grid[row-2][col] and
                self.grid[row-1][col].gem_type == self.grid[row-2][col].gem_type):
                if self.grid[row-1][col].gem_type in available_types:
                    available_types.remove(self.grid[row-1][col].gem_type)
        
        if not available_types:
            available_types = GEM_TYPES.copy()
        
        return random.choice(available_types)
    
    def select_gem(self, mouse_x, mouse_y):
        if self.is_swapping or self.is_dropping or self.is_checking:
            return None
        
        col = (mouse_x - GRID_OFFSET_X) // CELL_SIZE
        row = (mouse_y - GRID_OFFSET_Y) // CELL_SIZE
        
        if 0 <= row < GRID_SIZE and 0 <= col < GRID_SIZE:
            gem = self.grid[row][col]
            if gem:
                return gem
        return None
    
    def are_adjacent(self, gem1, gem2):
        if not gem1 or not gem2:
            return False
        row_diff = abs(gem1.row - gem2.row)
        col_diff = abs(gem1.col - gem2.col)
        return (row_diff == 1 and col_diff == 0) or (row_diff == 0 and col_diff == 1)
    
    def swap_gems(self, gem1, gem2):
        if not gem1 or not gem2 or not self.are_adjacent(gem1, gem2):
            return False
        
        self.is_swapping = True
        self.swap_count += 1
        
        row1, col1 = gem1.row, gem1.col
        row2, col2 = gem2.row, gem2.col
        
        gem1.is_being_swapped = True
        gem2.is_being_swapped = True
        
        gem1.set_grid_position(row2, col2)
        gem2.set_grid_position(row1, col1)
        
        self.grid[row1][col1] = gem2
        self.grid[row2][col2] = gem1
        
        return True
    
    def check_for_matches(self):
        matched_gems = set()
        
        for row in range(GRID_SIZE):
            col = 0
            while col < GRID_SIZE:
                if not self.grid[row][col]:
                    col += 1
                    continue
                current_type = self.grid[row][col].gem_type
                match_length = 1
                
                while (col + match_length < GRID_SIZE and 
                       self.grid[row][col + match_length] and 
                       self.grid[row][col + match_length].gem_type == current_type):
                    match_length += 1
                
                if match_length >= 3:
                    for i in range(match_length):
                        matched_gems.add((row, col + i))
                
                col += 1
        
        for col in range(GRID_SIZE):
            row = 0
            while row < GRID_SIZE:
                if not self.grid[row][col]:
                    row += 1
                    continue
                current_type = self.grid[row][col].gem_type
                match_length = 1
                
                while (row + match_length < GRID_SIZE and 
                       self.grid[row + match_length][col] and 
                       self.grid[row + match_length][col].gem_type == current_type):
                    match_length += 1
                
                if match_length >= 3:
                    for i in range(match_length):
                        matched_gems.add((row + i, col))
                
                row += 1
        
        return matched_gems
    
    def remove_matched_gems(self, matched_gems):
        total_removed = len(matched_gems)
        for row, col in matched_gems:
            if self.grid[row][col]:
                gem_type = self.grid[row][col].gem_type
                self.gem_counts[gem_type] += 1
                self.grid[row][col] = None
        
        if total_removed >= 3:
            self.score += (total_removed - 2) * 10
    
    def drop_gems(self):
        self.is_dropping = True
        
        for col in range(GRID_SIZE):
            empty_rows = []
            for row in range(GRID_SIZE - 1, -1, -1):
                if self.grid[row][col] is None:
                    empty_rows.append(row)
                elif empty_rows:
                    gem = self.grid[row][col]
                    target_row = empty_rows.pop(0)
                    self.grid[row][col] = None
                    self.grid[target_row][col] = gem
                    gem.set_grid_position(target_row, col)
                    empty_rows.append(row)
        
        for col in range(GRID_SIZE):
            empty_spaces = 0
            for row in range(GRID_SIZE):
                if self.grid[row][col] is None:
                    empty_spaces += 1
            
            for i in range(empty_spaces):
                row = empty_spaces - i - 1
                gem_type = random.choice(GEM_TYPES)
                gem = Gem(gem_type, row - empty_spaces, col)
                gem.set_grid_position(row, col)
                self.grid[row][col] = gem
    
    def update_animations(self):
        any_moving = False
        for row in range(GRID_SIZE):
            for col in range(GRID_SIZE):
                if self.grid[row][col]:
                    self.grid[row][col].update_position()
                    if self.grid[row][col].is_moving:
                        any_moving = True
        
        if not any_moving:
            if self.is_swapping:
                self.is_swapping = False
                for row in range(GRID_SIZE):
                    for col in range(GRID_SIZE):
                        if self.grid[row][col]:
                            self.grid[row][col].is_being_swapped = False
            elif self.is_dropping:
                self.is_dropping = False
        
        return any_moving
    
    def draw(self, surface):
        for row in range(GRID_SIZE):
            for col in range(GRID_SIZE):
                if self.grid[row][col]:
                    is_selected = (self.selected_gem == self.grid[row][col])
                    self.grid[row][col].draw(surface, is_selected)
    
    def has_any_moving(self):
        for row in range(GRID_SIZE):
            for col in range(GRID_SIZE):
                if self.grid[row][col] and self.grid[row][col].is_moving:
                    return True
        return False
    
    def check_playable(self):
        for row in range(GRID_SIZE):
            for col in range(GRID_SIZE):
                current = self.grid[row][col]
                if not current:
                    continue
                
                if col + 1 < GRID_SIZE:
                    right = self.grid[row][col + 1]
                    if right and current.gem_type != right.gem_type:
                        self._simulate_swap(current, right)
                        if self.check_for_matches():
                            self._simulate_swap(current, right)
                            return True
                        self._simulate_swap(current, right)
                
                if row + 1 < GRID_SIZE:
                    down = self.grid[row + 1][col]
                    if down and current.gem_type != down.gem_type:
                        self._simulate_swap(current, down)
                        if self.check_for_matches():
                            self._simulate_swap(current, down)
                            return True
                        self._simulate_swap(current, down)
        
        return False
    
    def _simulate_swap(self, gem1, gem2):
        row1, col1 = gem1.row, gem1.col
        row2, col2 = gem2.row, gem2.col
        
        self.grid[row1][col1] = gem2
        self.grid[row2][col2] = gem1
        
        gem1.row, gem1.col = row2, col2
        gem2.row, gem2.col = row1, col1
