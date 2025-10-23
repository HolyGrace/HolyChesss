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
        self.checked_king_pos = None
        self.valid_moves = []
        self.last_move = None
        self.turn = "white"
        
        # Initialize Pygame mixer
        pygame.mixer.init()
        self.sounds = {
            "move": pygame.mixer.Sound("assets/sounds/Move.ogg"),
            "capture": pygame.mixer.Sound("assets/sounds/Capture.ogg"),
        }
    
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
                # If the same piece is clicked, it is deselected
                if self.selected == (row, col):
                    self.selected = None
                    self.valid_moves = []
                    return
                
                piece = self.board.grid[self.selected[0]][self.selected[1]]
                target = self.board.grid[row][col]
                
                if target and target.color == piece.color:
                    self.selected = (row, col)
                    self.valid_moves = []
                    
                    for i in range(8):
                        for j in range(8):
                            if target.is_valid_move((row, col), (i, j), self.board.grid):
                                self.valid_moves.append((i, j))
                    return
                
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
                        self.last_move = (self.selected, (row, col))
                        
                        if original_piece:
                            self.sounds["capture"].play()
                        else:
                            self.sounds["move"].play() 
                        
                        next_turn = "black" if self.turn == "white" else "white"
                        check_pos = self.board.is_in_check(next_turn)
                        
                        if self.board.is_checkmate(next_turn):
                            print(f"Checkmate! {self.turn} wins!")
                            self.checked_king_pos = check_pos
                        elif self.board.is_in_check(next_turn):
                            print(f"Check to {next_turn}!")
                            self.checked_king_pos = check_pos
                        else:
                            self.checked_king_pos = None
                                
                        self.turn = next_turn
                        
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
                    # Click on an opponent's piece or an empty square
                    self.selected = None
                    self.valid_moves = []                    
        
        # Click outside the board                
        else:
            self.selected = None
            self.valid_moves = []
            
        if __debug__:
            print("Selected: ", self.selected, "| Valid Moves: ", self.valid_moves)
                    
    def update(self, screen_size):
        self.board_render.draw(self.board.grid, screen_size, self.valid_moves, self.selected, self.last_move, self.checked_king_pos)
        