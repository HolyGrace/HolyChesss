import pygame

class Board():
    def __init__(self, screen_size):
        self.screen_size = screen_size
    
    def draw(self, screen):
        square_size = self.screen_size[1]/8
        prymary_color = (238, 238, 210)
        secundary_color = (118, 150, 86)
        
        if self.screen_size[0] > self.screen_size[1]:
            screen_resize = (self.screen_size[0] - self.screen_size[1])/2
            
            for i in range(8):
                for j in range(8):
                    rect = pygame.Rect(
                        int((i*square_size) + screen_resize), 
                        int(j*square_size), 
                        int(square_size + 1), 
                        int(square_size + 1)
                    )
                    if (i+j)%2 == 0:
                        pygame.draw.rect(screen, prymary_color, rect)
                    else:
                        pygame.draw.rect(screen, secundary_color, rect)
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
                        pygame.draw.rect(screen, prymary_color, rect)
                    else:
                        pygame.draw.rect(screen, secundary_color, rect)
                    