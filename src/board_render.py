import pygame

class BoardRender:
    def __init__(self, screen):
        self.screen = screen
        self.pieces_assets = {}
        
    def load_pieces(self, square_size):
        self.pieces_assets = {}
        
        for color in ['b', 'w']:
            for name in ['P', 'R', 'N', 'B', 'Q', 'K']:
                path = f"assets/sprites/pieces/{color}{name}.png"
                asset = pygame.image.load(path).convert_alpha()
                asset = pygame.transform.smoothscale(asset, (int(square_size), int(square_size)))
                self.pieces_assets[f"{color}{name}"] = asset

    def draw(self, board, screen_size, valid_moves=None, selected=None):
        width, height = screen_size
        square_size = min(width, height) // 8
        prymary_color = (240, 216, 180)
        secundary_color = (181, 136, 98)
        # Light highlight color and dark highlight color
        light_hc = (129, 150, 105)
        dark_hc = (100, 110, 64)
        
        x_offset = (width - 8 * square_size) // 2
        y_offset = (height - 8 * square_size) // 2
        
        if not self.pieces_assets or self.pieces_assets[list(self.pieces_assets.keys())[0]].get_width() != square_size:
            self.load_pieces(square_size)
            
        for i in range(8):
            for j in range(8):
                color = prymary_color if (i+j)%2 == 0 else secundary_color
                rect = pygame.Rect(
                    int((i*square_size) + x_offset), 
                    int(j*square_size) + y_offset, 
                    int(square_size + 1), 
                    int(square_size + 1)
                )
                
                if selected == (j, i):
                    if (i + j) % 2 == 0:
                        color = light_hc
                    else:
                        color = dark_hc
                
                pygame.draw.rect(self.screen, color, rect)
        
                piece = board[j][i]
                if piece:
                    key = piece.symbol()
                    asset = self.pieces_assets.get(key)
                    if asset:
                        self.screen.blit(asset, rect.topleft)
                        
        if valid_moves:
            for move in valid_moves:
                row, col = move
                
                if (row + col) % 2 == 0:
                    color_hints = light_hc
                else:
                    color_hints = dark_hc
                    
                x = x_offset + move[1] * square_size + square_size / 2
                y = y_offset + move[0] * square_size + square_size / 2
                pygame.draw.circle(self.screen, color_hints, (x, y), square_size / 6)
