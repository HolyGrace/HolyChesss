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
        self.valid_moves = []
        self.turn = "white"
    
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
                if self.selected == (row, col):
                    self.selected = None
                    self.valid_moves = []
                    return
                
                piece = self.board.grid[self.selected[0]][self.selected[1]]
                
                if piece and piece.is_valid_move(self.selected, (row, col), self.board.grid):
                    original_piece = self.board.grid[row][col]
                    self.board.grid[row][col] = piece
                    self.board.grid[self.selected[0]][self.selected[1]] = None
                    
                    in_check = self.board.is_in_check(self.turn)
                    
                    if in_check:
                        self.board.grid[self.selected[0]][self.selected[1]] = piece 
                        self.board.grid[row][col] = original_piece
                        print("Invalid move: You can't put your king in check")
                    else:                    
                        piece.position = (row, col)
                        self.turn = "black" if self.turn == "white" else "white"
                        print(f"Turn: {self.turn}")
                        
                    self.selected = None
                    self.valid_moves = []
                    
                else:
                    self.selected = None
                    self.valid_moves = []
                
            else:
                piece = self.board.grid[row][col]
                if piece and piece.color == self.turn:
                    self.selected = (row, col)
                    self.valid_moves = []
                    
                    for i in range(8):
                        for j in range(8):
                            if piece.is_valid_move(self.selected, (i, j), self.board.grid):
                                original_piece = self.board.grid[i][j]
                                self.board.grid[i][j] = piece
                                self.board.grid[self.selected[0]][self.selected[1]] = None
                                still_in_check = self.board.is_in_check(piece.color)
                                
                                self.board.grid[self.selected[0]][self.selected[1]] = piece
                                self.board.grid[i][j] = original_piece

                                if not still_in_check:
                                    self.valid_moves.append((i, j))
                else:
                    self.selected = None
                    self.valid_moves = []                    
                        
        else:
            self.selected = None
            self.valid_moves = []
            
        if __debug__:
            print("Selected: ", self.selected, "| Valid Moves: ", self.valid_moves)
                    
    def update(self, screen_size):
        self.board_render.draw(self.board.grid, screen_size, self.valid_moves)
        