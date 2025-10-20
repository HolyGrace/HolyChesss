import pygame
from board import Board
from board_render import BoardRender
from game import Game

pygame.init()
screen_size = (500, 500)
# flags = pygame.OPENGL | pygame.FULLSCREEN
flags = pygame.RESIZABLE
screen = pygame.display.set_mode(screen_size, flags)
pygame.display.set_caption("HolyChess")

game = Game(screen)
clock = pygame.time.Clock()
runnig = True

while runnig:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            runnig = False
            
        if event.type == pygame.VIDEORESIZE:
            screen_size = (event.w, event.h)
            screen = pygame.display.set_mode(screen_size, flags)
            game.board_render.screen = screen
            
        if event.type == pygame.MOUSEBUTTONDOWN:
            game.handle_click(event.pos, screen_size)
            
    screen.fill((0, 0, 0))
    game.update(screen_size)
    pygame.display.update()
    clock.tick(60)

pygame.quit()