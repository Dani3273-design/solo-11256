#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import pygame
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from kernel.ui import UI
from kernel.control import GameControl
from kernel.gem import GRID_OFFSET_X, GRID_OFFSET_Y, CELL_SIZE, GRID_SIZE

def main():
    ui = UI()
    ui.initialize()
    
    screen_size = ui.get_screen_size()
    screen = pygame.display.set_mode(screen_size)
    pygame.display.set_caption("宝石消消乐")
    
    clock = pygame.time.Clock()
    
    game_control = GameControl(ui)
    
    running = True
    
    try:
        while running:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                
                elif event.type == pygame.MOUSEBUTTONDOWN:
                    if event.button == 1:
                        mouse_x, mouse_y = event.pos
                        game_control.handle_click(mouse_x, mouse_y)
            
            game_control.update()
            
            game_control.draw(screen)
            
            pygame.display.flip()
            
            clock.tick(60)
            
    finally:
        game_control.cleanup()
        pygame.quit()
        sys.exit()

if __name__ == "__main__":
    main()
