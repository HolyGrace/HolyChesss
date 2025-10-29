from abc import ABC, abstractmethod


class Piece(ABC):
    """Abstract base class for all chess pieces.

    Attributes
    ----------
    color : str
        Either "white" or "black".
    position : tuple[int,int]
        Current (row, col) of the piece on the board.
    has_moved : bool
        Whether the piece has previously moved (affects castling and pawn
        initial two-square advance).
    """

    def __init__(self, color, position):
        self.color = color
        self.position = position
        self.has_moved = False
        
    @abstractmethod
    def symbol(self):
        """Return a short string used by the renderer to identify the piece asset.

        Example: ``'wK'`` for white king, ``'bP'`` for black pawn.
        """
        raise NotImplementedError
    
    def is_enemy(self, target):
        """Return True if ``target`` is a piece of the opposite color."""
        return target is not None and target.color != self.color

    def is_empty(self, target):
        """Return True if ``target`` is ``None`` (empty square)."""
        return target is None

    def same_color(self, target):
        """Return True if ``target`` is a piece of the same color."""
        return target is not None and target.color == self.color
        

class Pawn(Piece):
    def symbol(self):
        return f"{'w' if self.color == 'white' else 'b'}P"
    
    def is_valid_move(self, start, end, board, en_passant_target=None):
        """Validate pawn movement including initial two-square advance and en-passant.

        This method checks only the pawn's movement and capture rules. It
        does not check whether moving the pawn would leave the king in
        check.
        """
        start_row, start_col = start
        end_row, end_col = end
        direction = -1 if self.color == 'white' else 1
        target = board[end_row][end_col]
        
        is_first_move = not self.has_moved
        
        # Advance simple move
        if start_col == end_col and self.is_empty(target):
            if end_row - start_row == direction:
                return True
            if is_first_move and end_row - start_row == 2 * direction and self.is_empty(board[start_row + direction][start_col]):
                return True

        # Capture diagonally move
        if abs(end_col - start_col) == 1 and end_row - start_row == direction:
            if self.is_enemy(target):
                return True
            
            if (end_row, end_col) == en_passant_target and self.is_empty(target):
                return True

        return False
    

class Rook(Piece):
    def symbol(self):
        return f"{'w' if self.color == 'white' else 'b'}R"
    
    def is_valid_move(self, start, end, board):
        """Validate a rook's straight-line move (horizontal or vertical).

        The function returns True if all squares between start and end are
        empty and the destination is empty or occupied by an enemy.
        """
        start_row, start_col = start
        end_row, end_col = end
        target = board[end_row][end_col]
        
        # Horizontal or vertical movement only
        if start_row != end_row and start_col != end_col:
            return False

        # Check if the path is clear
        if start_row == end_row:
            step = 1 if end_col > start_col else -1
            for c in range(start_col + step, end_col, step):
                if board[start_row][c]:
                    return False
        else:
            step = 1 if end_row > start_row else -1
            for r in range(start_row + step, end_row, step):
                if board[r][start_col]:
                    return False

        # Allow if target is empty or an enemy
        return self.is_empty(target) or self.is_enemy(target)
    

class Knight(Piece):
    def symbol(self):
        return f"{'w' if self.color == 'white' else 'b'}N"
    
    def is_valid_move(self, start, end, board):
        """Validate a knight move (L-shape)."""
        start_row, start_col = start
        end_row, end_col = end
        target = board[end_row][end_col]
        
        dr, dc = abs(end_row - start_row), abs(end_col - start_col)
        
        if (dr, dc) in [(1, 2), (2, 1)]:
            return self.is_empty(target) or self.is_enemy(target)
        return False


class Bishop(Piece):
    def symbol(self):
        return f"{'w' if self.color == 'white' else 'b'}B"
    
    def is_valid_move(self, start, end, board):
        """Validate a bishop's diagonal move.

        Checks that the move is along a diagonal and that all squares
        between start and end are empty.
        """
        start_row, start_col = start
        end_row, end_col = end
        target = board[end_row][end_col]
        
        dr = end_row - start_row
        dc = end_col - start_col
        
        if abs(dr) != abs(dc):
            return False
        
        step_row = 1 if dr > 0 else -1
        step_col = 1 if dc > 0 else -1
        
        row, col = start_row + step_row, start_col + step_col
        
        while (row, col) != (end_row, end_col):
            if board[row][col]:
                return False
            row += step_row
            col += step_col

        return self.is_empty(target) or self.is_enemy(target)
    

class Queen(Piece):
    def symbol(self):
        return f"{'w' if self.color == 'white' else 'b'}Q"
    
    def is_valid_move(self, start, end, board):    
        """Validate a queen move by delegating to rook/bishop logic.

        The queen moves like a rook or a bishop; this method creates small
        temporary helpers to reuse that logic.
        """
        # Rook-like movement
        if start[0] == end[0] or start[1] == end[1]:
            temp_rook = Rook(self.color, start)
            if not temp_rook.is_valid_move(start, end, board):
                return False
        # Bishop-like movement
        elif abs(start[0] - end[0]) == abs(start[1] - end[1]):
            temp_bishop = Bishop(self.color, start)
            if not temp_bishop.is_valid_move(start, end, board):
                return False
        else:
            return False
            
        return True
    

class King(Piece):
    def symbol(self):
        return f"{'w' if self.color == 'white' else 'b'}K"
    
    def is_valid_move(self, start, end, board):
        """Validate the king's one-square move (castling evaluated elsewhere).

        This method only checks the one-square movement rule and whether
        the target square is empty or contains an enemy. Castling logic
        (including attacked squares) is handled by :class:`Board`.
        """
        start_row, start_col = start
        end_row, end_col = end
        target = board[end_row][end_col]
        
        dr = abs(end_row - start_row)
        dc = abs(end_col - start_col)
        
        if dr <= 1 and dc <= 1:
            return self.is_empty(target) or self.is_enemy(target)
        return False
        