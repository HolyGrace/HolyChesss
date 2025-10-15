import pygame
from board import Board
from board_render import BoardRender

pygame.init()
screen_size = (500, 500)
# flags = pygame.OPENGL | pygame.FULLSCREEN
flags = pygame.RESIZABLE
screen = pygame.display.set_mode((screen_size), flags)
pygame.display.set_caption("HolyChess")

board_render = BoardRender(screen_size)
board = Board()

clock = pygame.time.Clock()
runnig = True

while runnig:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            runnig = False
            
        if event.type == pygame.VIDEORESIZE:
            screen_size = (event.w, event.h)
            print(screen_size)
            screen = pygame.display.set_mode((screen_size), flags)
            board = Board(screen_size)
            
    screen.fill((0, 0, 0))
    board_render.draw(screen)
    board.setup_pieces()
    pygame.display.update()
    
    clock.tick(60)
    
pygame.quit()