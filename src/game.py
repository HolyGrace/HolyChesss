import pygame
from board import Board
from board_render import BoardRender
from piece import Queen, Rook, Knight, Bishop, Pawn, King


class Game:
    """High level game controller handling state, moves and input.

    Parameters
    ----------
    screen : pygame.Surface
        Surface used for rendering and audio initialization.
    """

    def __init__(self, screen):
        self.screen = screen
        self.board = Board()
        self.board.setup_pieces()
        self.board_render = BoardRender(screen)

        # Selection / UI
        self.selected = None
        self.valid_moves = []
        self.checked_king_pos = None
        self.last_move = None
        self.turn = "white"

        # Special rules state
        self.en_passant_target = None  # Square (row, col) vulnerable to 'en passant'
        self.awaiting_promotion = None  # Square (row, col) of pawn to be promoted
        self.game_over = False
        self.game_result = ""

        # Initialize sounds (may raise if mixer or files are unavailable)
        pygame.mixer.init()
        self.sounds = {
            "move": pygame.mixer.Sound("assets/sounds/Move.ogg"),
            "capture": pygame.mixer.Sound("assets/sounds/Capture.ogg"),
        }

    def handle_click(self, pos, screen_size):
        """Handle a mouse click at pixel coordinates ``pos``.

        This method converts the pixel position into a board square and
        either selects a piece, attempts a move, or forwards the click to
        the promotion UI when applicable. If the game is over the click
        is ignored.
        """

        if self.game_over:
            return

        if self.awaiting_promotion:
            self._handle_promotion_click(pos, screen_size)
            return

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
            print(f"En Passant Target: {self.en_passant_target}")

    def _handle_selection(self, row, col):
        """Select the piece at (row, col) if it belongs to the current turn.

        On success sets ``self.selected`` and computes ``self.valid_moves``.
        """
        piece = self.board.grid[row][col]
        if piece and piece.color == self.turn:
            self.selected = (row, col)
            self.valid_moves = self._calculate_all_legal_moves_for_piece(piece, (row, col))
        else:
            self._clear_selection()

    def _handle_move_or_reselect(self, row, col):
        """When a piece is selected, either move it to (row,col) or change selection.

        If the clicked square contains a friendly piece, the selection is
        changed. If the target is one of the precalculated valid moves the
        move is attempted.
        """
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
        if (row, col) in self.valid_moves:
            self._attempt_move(piece, row, col)
        else:
            self._clear_selection()

    def _attempt_move(self, piece, row, col):
        """Perform the move for ``piece`` to (row, col) with rule handling.

        This method updates the model, handles en-passant captures,
        castling rook motion, pawn promotion state, plays sounds and
        validates that the move does not leave the mover's king in check.
        """
        start_pos = self.selected
        start_row, start_col = start_pos
        end_pos = (row, col)

        is_en_passant = isinstance(piece, Pawn) and end_pos == self.en_passant_target
        if is_en_passant:
            # The captured piece is *behind* the Pawn
            capture_row = start_row
            capture_col = col
            original_piece = self.board.grid[capture_row][capture_col]
            self.board.grid[capture_row][capture_col] = None
        else:
            original_piece = self.board.grid[row][col]

        # Apply temporary move
        self.board.grid[row][col] = piece
        self.board.grid[start_pos[0]][start_pos[1]] = None

        is_castle = isinstance(piece, King) and abs(start_col - col) == 2
        rook_start = None
        rook_end = None
        if is_castle:
            if col == 6:
                rook_start, rook_end = (row, 7), (row, 5)
            elif col == 2:
                rook_start, rook_end = (row, 0), (row, 3)
            
            # Temporarily move the rook
            self.board.grid[rook_end[0]][rook_end[1]] = self.board.grid[rook_start[0]][rook_start[1]]
            self.board.grid[rook_start[0]][rook_start[1]] = None


        # If the move already puts the king in check, revert it
        if self.board.is_in_check(self.turn):
            self.board.grid[start_pos[0]][start_pos[1]] = piece
            self.board.grid[row][col] = original_piece # Devolver pieza capturada (o None)
            
            # Revert en passant if necessary
            if is_en_passant:
                self.board.grid[capture_row][capture_col] = original_piece
            
            # Revert castling if necessary
            if is_castle:
                self.board.grid[rook_start[0]][rook_start[1]] = self.board.grid[rook_end[0]][rook_end[1]]
                self.board.grid[rook_end[0]][rook_end[1]] = None

            print("Invalid move: You can't put your king in check")
            return
        
        # Update piece state
        piece.position = end_pos
        piece.has_moved = True
        self.last_move = (start_pos, end_pos)
        
        # Permanently move the rook (castling)
        if is_castle:
            rook = self.board.grid[rook_end[0]][rook_end[1]]
            rook.position = rook_end
            rook.has_moved = True

        self._play_sound(original_piece or is_en_passant)

        if isinstance(piece, Pawn) and abs(start_row - row) == 2:
            self.en_passant_target = (start_row + (1 if piece.color == 'black' else -1), start_col)
        else:
            self.en_passant_target = None

        if isinstance(piece, Pawn) and (row == 0 or row == 7):
            self.awaiting_promotion = end_pos
            self._clear_selection()
            return

        self._update_game_state()

    def _calculate_all_legal_moves_for_piece(self, piece, pos):
        """Return all legal destination squares for ``piece`` at ``pos``.

        The function consults the piece's basic movement rules and then
        filters out moves that would leave the player's own king in check.
        Castling moves for the king are appended as applicable.
        """
        valid = []
        for i in range(8):
            for j in range(8):
                is_valid_basic_move = False
                if isinstance(piece, Pawn):
                    is_valid_basic_move = piece.is_valid_move(pos, (i, j), self.board.grid, self.en_passant_target)
                else:
                    is_valid_basic_move = piece.is_valid_move(pos, (i, j), self.board.grid)

                if is_valid_basic_move:
                    if self._move_leaves_king_safe(pos, (i, j)):
                        valid.append((i, j))
        
        if isinstance(piece, King):
            castling_moves = self.board.get_valid_castling_moves(piece, pos)
            for move in castling_moves:
                valid.append(move)
                
        return valid
    
    def _move_leaves_king_safe(self, start_pos, end_pos):
        """Return True if performing the move from ``start_pos`` to ``end_pos`` keeps king safe.

        The method simulates the move on the board and queries
        :py:meth:`Board.is_in_check` for the moving side. The board is
        reverted before returning.
        """
        piece = self.board.grid[start_pos[0]][start_pos[1]]
        target_piece = self.board.grid[end_pos[0]][end_pos[1]]
        
        # Simulate
        self.board.grid[end_pos[0]][end_pos[1]] = piece
        self.board.grid[start_pos[0]][start_pos[1]] = None

        is_safe = not self.board.is_in_check(piece.color)

        # Revert the move
        self.board.grid[start_pos[0]][start_pos[1]] = piece
        self.board.grid[end_pos[0]][end_pos[1]] = target_piece
        
        return is_safe
    
    def _get_all_legal_moves_for_color(self, color):
        """Return a flat list of legal moves for all pieces of ``color``.

        The returned list contains destination squares; callers should
        combine these with piece positions if needed.
        """
        all_moves = []
        for piece, pos in self.board.pieces_of_color(color):
            moves = self._calculate_all_legal_moves_for_piece(piece, pos)
            if moves:
                all_moves.extend(moves)
        return all_moves
    
    def _update_game_state(self):
        """Recalculate checks, checkmate/stalemate and advance the turn.

        This updates internal flags such as ``self.checked_king_pos``,
        ``self.game_over`` and ``self.game_result``. If the game continues
        the turn is switched.
        """
        next_turn = "black" if self.turn == "white" else "white"
        
        is_in_check = self.board.is_in_check(next_turn)
        all_legal_moves = self._get_all_legal_moves_for_color(next_turn)

        if is_in_check and not all_legal_moves:
            # Checkmate
            self.game_over = True
            self.game_result = f"Checkmate! {self.turn.capitalize()} wins!"
            self.checked_king_pos = is_in_check
            #self.sounds["game_over"].play()
        
        elif not is_in_check and not all_legal_moves:
            # Stalemate
            self.game_over = True
            self.game_result = "Stalemate! It's a draw!"
            #self.sounds["game_over"].play()
            
        elif is_in_check:
            # Only Check
            self.checked_king_pos = is_in_check
            
        else:
            self.checked_king_pos = None

        # If the game hasn't ended, switch turns
        if not self.game_over:
            self.turn = next_turn
            self._clear_selection()
        else:
            self._clear_selection()

    def _clear_selection(self):
        """Clear any current selection and the list of valid moves."""
        self.selected = None
        self.valid_moves = []

    def _get_square_from_pos(self, pos, screen_size):
        """Convert pixel coordinates to a board square (row, col).

        Returns (row, col) if inside the board area or (None, None) when the
        click was outside the board bounds.
        """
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
        """Play capture or move sound depending on whether ``original_piece`` existed.

        ``original_piece`` may be ``True`` in the code where en-passant
        captured state was passed; the method treats any truthy value as
        a capture.
        """
        if original_piece:
            self.sounds["capture"].play()
        else:
            self.sounds["move"].play()
            
    def _handle_promotion_click(self, pos, screen_size):
        """Handle a click when a pawn promotion is pending.

        The method maps the clicked promotion choice into the corresponding
        piece class (Queen, Rook, Knight, Bishop) and replaces the pawn on
        the board.
        """
        promo_row, promo_col = self.awaiting_promotion
        pawn = self.board.grid[promo_row][promo_col]
        if not pawn: return

        clicked_row, clicked_col = self._get_square_from_pos(pos, screen_size)
        if clicked_col != promo_col:
            return

        direction = 1 if promo_row == 0 else -1
        choices = [Queen, Rook, Knight, Bishop]
        
        chosen_class = None
        for i, choice_class in enumerate(choices):
            if clicked_row == promo_row + (i * direction):
                chosen_class = choice_class
                break
        
        if chosen_class:
            # Perform the promotion
            new_piece = chosen_class(pawn.color, (promo_row, promo_col))
            new_piece.has_moved = True # Importante si se promociona a Torre
            self.board.grid[promo_row][promo_col] = new_piece
            
            self.awaiting_promotion = None
            self._update_game_state()
            self.sounds["capture"].play()

    def update(self, screen_size):
        self.board_render.draw(
            self.board.grid,
            screen_size,
            self.valid_moves,
            self.selected,
            self.last_move,
            self.checked_king_pos,
            awaiting_promotion=self.awaiting_promotion
        )
        
        # Display game over text
        if self.game_over:
            font = pygame.font.SysFont(None, 50)
            text = font.render(self.game_result, True, (255, 255, 255))
            text_rect = text.get_rect(center=(screen_size[0] / 2, screen_size[1] / 2))
            
            s = pygame.Surface((text_rect.width + 20, text_rect.height + 20))
            s.set_alpha(150)
            s.fill((0,0,0))
            self.screen.blit(s, (text_rect.left - 10, text_rect.top - 10))
            
            self.screen.blit(text, text_rect)
