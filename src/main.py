"""Entry point for running the HolyChess pygame application.

This module creates the pygame window, initializes :class:`Game` and
runs a simple event loop. It is intentionally small – the game logic
and rendering live in separate modules.

Controls
--------
- Mouse click to select and move pieces.
- Window resize is supported; the board will remain centered.
"""

import pygame
from board import Board
from board_render import BoardRender
from game import Game


def main():
    """Start the pygame window and execute the main loop until quit."""

    pygame.init()
    screen_size = (500, 500)
    # flags = pygame.OPENGL | pygame.FULLSCREEN
    flags = pygame.RESIZABLE
    screen = pygame.display.set_mode(screen_size, flags)
    pygame.display.set_caption("HolyChess")

    game = Game(screen)
    clock = pygame.time.Clock()
    running = True

    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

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


if __name__ == '__main__':
    main()