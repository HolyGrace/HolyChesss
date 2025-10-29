import pygame

class BoardRender:
    LIGHT_SQUARE = (240, 216, 180)
    DARK_SQUARE = (181, 136, 98)
    LIGHT_HINT = (129, 150, 105)
    DARK_HINT = (100, 110, 64)
    LIGHT_HIGHLIGHT = (205, 210, 106)
    DARK_HIGHLIGHT = (170, 162, 58)
    LIGHT_CHECK = (205, 80, 80)
    DARK_CHECK = (163, 64, 64)
    
    """Canvas and asset manager for drawing the chess board.

    Parameters
    ----------
    screen : pygame.Surface
        The pygame surface where all drawing operations will be blitted.
    """

    def __init__(self, screen):
        self.screen = screen
        self.pieces_assets = {}
        
    def load_pieces(self, square_size):
        """Load and cache piece image assets scaled to ``square_size``.

        This method resets the asset cache and reloads images from the
        ``assets/sprites/pieces`` directory. Each image is scaled smoothly
        to ``(square_size, square_size)``.

        Parameters
        ----------
        square_size : int
            Size in pixels for each board square (and therefore each piece).
        """

        self.pieces_assets = {}

        for color in ['b', 'w']:
            for name in ['P', 'R', 'N', 'B', 'Q', 'K']:
                path = f"assets/sprites/pieces/{color}{name}.png"
                asset = pygame.image.load(path).convert_alpha()
                asset = pygame.transform.smoothscale(asset, (int(square_size), int(square_size)))
                self.pieces_assets[f"{color}{name}"] = asset

    def draw(self, board, screen_size, valid_moves=None, selected=None, last_move=None, checked_king_pos=None, awaiting_promotion=None):
        """Draw the entire board and optional visual overlays.

        Parameters
        ----------
        board : list[list[Optional[Piece]]]
            8x8 board matrix with piece instances or ``None``.
        screen_size : tuple[int, int]
            (width, height) of the surface where the board should be centered.
        valid_moves : list[tuple[int,int]] | None
            Optional list of squares that should be highlighted as valid moves
            for the currently selected piece.
        selected : tuple[int,int] | None
            Square (row, col) of the currently selected piece.
        last_move : tuple[tuple,int], tuple[int,int] | None
            Start and end squares of the last move ((r1,c1), (r2,c2)).
        checked_king_pos : tuple[int,int] | None
            If the king is in check, the king's square to highlight.
        awaiting_promotion : tuple[int,int] | None
            If a pawn promotion UI should be shown, the pawn's square.
        """
        width, height = screen_size
        square_size = min(width, height) // 8
        x_offset = (width - 8 * square_size) // 2
        y_offset = (height - 8 * square_size) // 2
        
        if not self.pieces_assets or self.pieces_assets[list(self.pieces_assets.keys())[0]].get_width() != square_size:
            self.load_pieces(square_size)
            
        for col in range(8):
            for row in range(8):
                rect = pygame.Rect(
                    int((col * square_size) + x_offset),
                    int((row * square_size) + y_offset),
                    int(square_size + 1),
                    int(square_size + 1),
                )
                self._draw_square(rect, row, col, selected, last_move, checked_king_pos)
                self._draw_piece(board, rect, row, col)
                
        if valid_moves:
            self._draw_valid_moves(board, valid_moves, selected, square_size, x_offset, y_offset)
            
        if awaiting_promotion:
            self._draw_promotion_ui(board, awaiting_promotion, square_size, x_offset, y_offset)
                        
    # Rendering submethods
    def _get_square_color(self, row, col):
        """Return the base color for a square given its coordinates.

        Uses a light/dark alternating pattern where (0,0) is a light square.
        """

        return self.LIGHT_SQUARE if (row + col) % 2 == 0 else self.DARK_SQUARE

    def _draw_square(self, rect, row, col, selected, last_move, checked_king_pos):
        """Draw a single square including selection, last-move and check highlights.

        Parameters mirror those used in :meth:`draw` but scoped to one cell.
        """
        color = self._get_square_color(row, col)

        # Selected square
        if selected == (row, col):
            color = self.LIGHT_HINT if (row + col) % 2 == 0 else self.DARK_HINT

        # Last move
        if last_move:
            start, end = last_move
            if (row, col) == start or (row, col) == end:
                color = self.LIGHT_HIGHLIGHT if (row + col) % 2 == 0 else self.DARK_HIGHLIGHT

        # Check
        if checked_king_pos and (row, col) == checked_king_pos:
            color = self.LIGHT_CHECK if (row + col) % 2 == 0 else self.DARK_CHECK

        pygame.draw.rect(self.screen, color, rect)

    def _draw_piece(self, board, rect, row, col):
        """Blit a piece image into ``rect`` if a piece exists at (row, col).

        The renderer looks up the asset by calling ``piece.symbol()`` which
        must match the keys created in :meth:`load_pieces` (e.g. ``'wK'``).
        """
        piece = board[row][col]
        if not piece:
            return
        asset = self.pieces_assets.get(piece.symbol())
        if asset:
            self.screen.blit(asset, rect.topleft)

    def _draw_valid_moves(self, board, valid_moves, selected, square_size, x_offset, y_offset):
        """Draw movement hints for squares in ``valid_moves``.

        Empty target squares are shown as hollow dots; enemy-occupied squares
        are shown with corner capture hints.
        """
        selected_piece = board[selected[0]][selected[1]] if selected else None

        for row, col in valid_moves:
            hint_color = self.LIGHT_HINT if (row + col) % 2 == 0 else self.DARK_HINT
            x = x_offset + col * square_size
            y = y_offset + row * square_size
            target = board[row][col]

            if not target:
                # Empty movement
                pygame.draw.circle(
                    self.screen,
                    hint_color,
                    (x + square_size / 2, y + square_size / 2),
                    square_size / 6,
                )
            elif selected_piece and target.color != selected_piece.color:
                # Capture movement
                self._draw_capture_hints(x, y, square_size, hint_color)

    def _draw_capture_hints(self, x, y, square_size, color):
        """Draw four corner triangles to suggest a capture on a square.

        Parameters
        ----------
        x, y : float
            Top-left pixel coordinates of the target square.
        square_size : float
            Pixel size of the square (used to compute corner offsets).
        color : tuple[int,int,int]
            RGB color used for the hint.
        """
        size = square_size * 0.18
        offset = square_size * 0.99

        corners = {
            "tl": [(x, y), (x + size, y), (x, y + size)],
            "tr": [(x + offset, y), (x + offset - size, y), (x + offset, y + size)],
            "bl": [(x, y + offset), (x + size, y + offset), (x, y + offset - size)],
            "br": [(x + offset, y + offset), (x + offset - size, y + offset), (x + offset, y + offset - size)],
        }

        for points in corners.values():
            pygame.draw.polygon(self.screen, color, points)
            
    def _draw_promotion_ui(self, board, pos, square_size, x_offset, y_offset):
        """Render a simple promotion picker adjacent to the pawn at ``pos``.

        The UI draws the four usual promotion choices (Q, R, N, B) in the
        direction away from the pawn's starting rank so it remains on-screen.
        """
        row, col = pos
        pawn = board[row][col]
        if not pawn: return
        
        color_char = 'w' if pawn.color == 'white' else 'b'
        choices = ['Q', 'R', 'N', 'B']
        
        # Draw towards the bottom if it's white (row 0), towards the top if it's black (row 7)
        direction = 1 if row == 0 else -1 
        
        for i, piece_char in enumerate(choices):
            draw_row = row + (i * direction)
            if not (0 <= draw_row < 8): break  # Don't draw outside the board boundaries
                
            rect = pygame.Rect(
                int((col * square_size) + x_offset),
                int((draw_row * square_size) + y_offset),
                int(square_size + 1),
                int(square_size + 1)
            )
            
            # Draw a resolved background
            bg_color = self.LIGHT_HIGHLIGHT if (draw_row + col) % 2 == 0 else self.DARK_HIGHLIGHT
            pygame.draw.rect(self.screen, bg_color, rect)
            
            # Highlight the chosen piece
            asset_key = f"{color_char}{piece_char}"
            asset = self.pieces_assets.get(asset_key)
            if asset:
                self.screen.blit(asset, rect.topleft)
            