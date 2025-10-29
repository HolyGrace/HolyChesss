"""Board representation and rule helpers for HolyChess.

This module implements a minimal 8x8 board container and helpers for
common chess queries such as locating the king, enumerating pieces by
color, detecting attacks on squares, and validating special moves like
castling.

The board stores pieces in ``self.grid`` as an 8x8 list-of-lists where
each cell is either ``None`` or an instance of a piece class defined in
``piece.py`` (Pawn, Rook, Knight, Bishop, Queen, King).
"""

from piece import Pawn, Rook, Knight, Bishop, Queen, King


class Board():
    """Container and rule helpers for an 8x8 chessboard.

    Attributes
    ----------
    grid : list[list[Optional[Piece]]]
        8x8 matrix with piece instances or ``None``.
    """

    def __init__(self):
        """Create an empty 8x8 board (all squares set to ``None``)."""
        self.grid = [[None for i in range(8)] for j in range(8)]
    
    def setup_pieces(self):
        """Place the standard initial chess piece setup on the board.

        Pawns are placed on ranks 2 and 7 (indices 1 and 6). The back rank
        uses the standard R N B Q K B N R ordering for both colors.
        """
        for i in range(8):
            self.grid[1][i] = Pawn("black", (1, i))
            self.grid[6][i] = Pawn("white", (6, i))
            
        order = [Rook, Knight, Bishop, Queen, King, Bishop, Knight, Rook]
        for i, cls in enumerate(order):
            self.grid[0][i] = cls("black", (0, i))
            self.grid[7][i] = cls("white", (7, i))
            
    def find_king(self, color):
        """Return the (row, col) of the king of ``color`` or ``None``.

        Parameters
        ----------
        color : str
            "white" or "black".
        """
        for row, line in enumerate(self.grid):
            for col, piece in enumerate(line):
                if piece and piece.color == color and isinstance(piece, King):
                    return (row, col)
        return None

    def pieces_of_color(self, color):
        """Yield a list of tuples (piece, (row, col)) for pieces of ``color``.

        This helper is useful to iterate over all pieces belonging to one
        side for move generation and threat detection.
        """

        return [
            (piece, (r, c))
            for r, row in enumerate(self.grid)
            for c, piece in enumerate(row)
            if piece and piece.color == color
        ]

    def is_path_clear(self, start, end):
        """Return True if all squares strictly between ``start`` and ``end`` are empty.

        This is a utility used by sliding pieces (rook, bishop, queen) to
        determine whether a straight-line path is unobstructed.
        """
        start_row, start_col = start
        end_row, end_col = end

        d_row = end_row - start_row
        d_col = end_col - start_col

        step_row = (d_row // abs(d_row)) if d_row != 0 else 0
        step_col = (d_col // abs(d_col)) if d_col != 0 else 0

        row, col = start_row + step_row, start_col + step_col
        while (row, col) != (end_row, end_col):
            if self.grid[row][col] is not None:
                return False
            row += step_row
            col += step_col
        return True
    
    def _is_square_attacked(self, pos, enemy_color):
        """Internal: return True if any piece of ``enemy_color`` attacks ``pos``.

        The function calls each piece's ``is_valid_move`` method. Some
        piece implementations accept an additional ``en_passant_target``
        argument; this method attempts both call signatures to be forgiving.
        """
        for piece, (r, c) in self.pieces_of_color(enemy_color):
            try:
                if piece.is_valid_move((r, c), pos, self.grid):
                    return True
            except TypeError:
                if piece.is_valid_move((r, c), pos, self.grid, en_passant_target=None):
                    return True
        return False
                    
    def is_in_check(self, color):
        """Return the king position (row, col) if ``color`` is in check, else None.

        The function searches for the king and then checks whether any
        opposing piece has a legal move that targets the king square.
        """
        king_pos = self.find_king(color)
        if not king_pos:
            return None

        enemy_color = "black" if color == "white" else "white"

        for piece, (r, c) in self.pieces_of_color(enemy_color):
            if piece.is_valid_move((r, c), king_pos, self.grid):
                return king_pos
        return None
    
    def get_valid_castling_moves(self, king, king_pos):
        """Return a list of squares the king may move to when castling.

        The method verifies that the king and the corresponding rook
        haven't moved, the path is clear and the squares the king crosses
        are not attacked.
        """
        moves = []
        if not king or king.has_moved:
            return []

        row, col = king_pos
        color = king.color
        enemy_color = "black" if color == "white" else "white"

        if self.is_in_check(color):
            return [] # You cannot castle when in check

        # 1. Short castling (King-side)
        rook_king_side = self.grid[row][7]
        if (
            rook_king_side
            and isinstance(rook_king_side, Rook)
            and not rook_king_side.has_moved
            and self.is_path_clear(king_pos, (row, 7))
        ):
            # Check that the squares of passage are not attacked
            if not self._is_square_attacked((row, 5), enemy_color) and \
               not self._is_square_attacked((row, 6), enemy_color):
                moves.append((row, 6))

        # 2. Long castling (Queen-side)
        rook_queen_side = self.grid[row][0]
        if (
            rook_queen_side
            and isinstance(rook_queen_side, Rook)
            and not rook_queen_side.has_moved
            and self.is_path_clear(king_pos, (row, 0))
        ):
            if not self._is_square_attacked((row, 3), enemy_color) and \
               not self._is_square_attacked((row, 2), enemy_color):
                moves.append((row, 2))
                
        return moves
    
    def is_checkmate(self, color):
        """Return True if ``color`` has no legal move and is in check.

        To detect checkmate the function ensures the side is in check and
        then simulates all legal moves for that color: if any move removes
        the check, the position is not checkmate.
        """
        if not self.is_in_check(color):
            return False

        for piece, (r, c) in self.pieces_of_color(color):
            for i in range(8):
                for j in range(8):
                    if piece.is_valid_move((r, c), (i, j), self.grid):
                        # Simulate the move
                        original_piece = self.grid[i][j]
                        self.grid[i][j] = piece
                        self.grid[r][c] = None

                        still_in_check = self.is_in_check(color)

                        # Revert the move
                        self.grid[r][c] = piece
                        self.grid[i][j] = original_piece

                        if not still_in_check:
                            return False
        return True
