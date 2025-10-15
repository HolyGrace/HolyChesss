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

    def draw(self, board, screen_size):
        square_size = screen_size[1]/8
        prymary_color = (240, 216, 180)
        secundary_color = (181, 136, 98)
        
        if not self.pieces_assets or self.pieces_assets[list(self.pieces_assets.keys())[0]].get_width() != square_size:
            self.load_pieces(square_size)
        
        if screen_size[0] > screen_size[1]:
            x_offset = (screen_size[0] - screen_size[1])/2
            
            for i in range(8):
                for j in range(8):
                    rect = pygame.Rect(
                        int((i*square_size) + x_offset), 
                        int(j*square_size), 
                        int(square_size + 1), 
                        int(square_size + 1)
                    )
                    if (i+j)%2 == 0:
                        pygame.draw.rect(self.screen, prymary_color, rect)
                    else:
                        pygame.draw.rect(self.screen, secundary_color, rect)
                        
                    piece = board[j][i]
                    if piece:
                        key = piece.symbol()
                        asset = self.pieces_assets.get(key)
                        if asset:
                            self.screen.blit(asset, rect.topleft)
        else:
            for i in range(8):
                for j in range(8):
                    rect = pygame.Rect(
                        int(i*square_size), 
                        int(j*square_size), 
                        int(square_size + 1), 
                        int(square_size + 1)
                        )
                    if (i+j)%2 == 0:
                        pygame.draw.rect(self.screen, prymary_color, rect)
                    else:
                        pygame.draw.rect(self.screen, secundary_color, rect)
                        
                    piece = board[j][i]
                    if piece:
                        key = piece.symbol()
                        asset = self.pieces_assets.get(key)
                        if asset:
                            self.screen.blit(asset, rect.topleft)
