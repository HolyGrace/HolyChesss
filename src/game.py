import pygame
from board import Board
from board_render import BoardRender

class Game:
    def __init__(self, screen):
        self.screen = screen
        self.board = Board()
        self.board.setup_pieces()
        self.board_render = BoardRender(screen)
        self.selected = None
    
    def handle_click(self, pos, screen_size):
        width, height = screen_size
        square_size = min(width, height) // 8
        x_offset = (width - 8 * square_size) // 2
        y_offset = (height - 8 * square_size) // 2
        
        x, y = pos
        col = int((x - x_offset) // square_size)
        row = int((y - y_offset) // square_size)
        
        if 0 <= row < 8 and 0 <= col < 8:
            if self.selected:
                piece = self.board.grid[self.selected[0]][self.selected[1]]
                if piece and piece.is_valid_move(self.selected, (row, col), self.board.grid):
                    self.board.grid[row][col] = piece
                    self.board.grid[self.selected[0]][self.selected[1]] = None
                    piece.position = (row, col)
                self.selected = None
            else:
                if self.board.grid[row][col]:
                    self.selected = (row, col)
                    
    def update(self, screen_size):
        self.board_render.draw(self.board.grid, screen_size)
        