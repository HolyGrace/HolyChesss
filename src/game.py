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
        self.checked_king_pos = None
        self.last_move = None
        self.turn = "white"

        # Initialize sounds
        pygame.mixer.init()
        self.sounds = {
            "move": pygame.mixer.Sound("assets/sounds/Move.ogg"),
            "capture": pygame.mixer.Sound("assets/sounds/Capture.ogg"),
        }

    def handle_click(self, pos, screen_size):
        row, col = self._get_square_from_pos(pos, screen_size)
        if row is None or col is None:
            self._clear_selection()
            return

        if self.selected:
            self._handle_move_or_reselect(row, col)
        else:
            self._handle_selection(row, col)

        if __debug__:
            print(f"Selected: {self.selected} | Valid Moves: {self.valid_moves}")

    def _handle_selection(self, row, col):
        piece = self.board.grid[row][col]
        if piece and piece.color == self.turn:
            self.selected = (row, col)
            self.valid_moves = self._calculate_valid_moves(piece, (row, col))
        else:
            self._clear_selection()

    def _handle_move_or_reselect(self, row, col):
        if self.selected == (row, col):
            # Deselect
            self._clear_selection()
            return

        piece = self.board.grid[self.selected[0]][self.selected[1]]
        target = self.board.grid[row][col]

        # If you click on another piece of the same color, change selection
        if target and target.color == piece.color:
            self._handle_selection(row, col)
            return

        # Try to move
        if piece and piece.is_valid_move(self.selected, (row, col), self.board.grid):
            self._attempt_move(piece, row, col)

    def _attempt_move(self, piece, row, col):
        original_piece = self.board.grid[row][col]
        start_pos = self.selected

        # Apply temporary movement
        self.board.grid[row][col] = piece
        self.board.grid[start_pos[0]][start_pos[1]] = None

        # If the move leaves the king in check, reverse it
        if self.board.is_in_check(self.turn):
            self.board.grid[start_pos[0]][start_pos[1]] = piece
            self.board.grid[row][col] = original_piece
            print("Invalid move: You can't put your king in check")
            return

        # Valid move, confirm
        piece.position = (row, col)
        self.last_move = (start_pos, (row, col))
        self._play_sound(original_piece)

        # Check or checkmate
        self._check_after_move(original_piece)
        self._switch_turn()

    def _calculate_valid_moves(self, piece, pos):
        valid = []
        for i in range(8):
            for j in range(8):
                if piece.is_valid_move(pos, (i, j), self.board.grid):
                    original_piece = self.board.grid[i][j]
                    self.board.grid[i][j] = piece
                    self.board.grid[pos[0]][pos[1]] = None
                    still_in_check = self.board.is_in_check(piece.color)
                    self.board.grid[pos[0]][pos[1]] = piece
                    self.board.grid[i][j] = original_piece
                    if not still_in_check:
                        valid.append((i, j))
        return valid

    def _check_after_move(self, original_piece):
        next_turn = "black" if self.turn == "white" else "white"
        check_pos = self.board.is_in_check(next_turn)

        if self.board.is_checkmate(next_turn):
            print(f"Checkmate! {self.turn} wins!")
            self.checked_king_pos = check_pos
        elif check_pos:
            print(f"Check to {next_turn}!")
            self.checked_king_pos = check_pos
        else:
            self.checked_king_pos = None

    def _switch_turn(self):
        self.turn = "black" if self.turn == "white" else "white"
        self._clear_selection()

    def _clear_selection(self):
        self.selected = None
        self.valid_moves = []

    def _get_square_from_pos(self, pos, screen_size):
        width, height = screen_size
        square_size = min(width, height) // 8
        x_offset = (width - 8 * square_size) // 2
        y_offset = (height - 8 * square_size) // 2

        x, y = pos
        col = int((x - x_offset) // square_size)
        row = int((y - y_offset) // square_size)

        if 0 <= row < 8 and 0 <= col < 8:
            return row, col
        return None, None

    def _play_sound(self, original_piece):
        if original_piece:
            self.sounds["capture"].play()
        else:
            self.sounds["move"].play()

    def update(self, screen_size):
        self.board_render.draw(
            self.board.grid,
            screen_size,
            self.valid_moves,
            self.selected,
            self.last_move,
            self.checked_king_pos,
        )
