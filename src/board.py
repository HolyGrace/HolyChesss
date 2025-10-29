from piece import Pawn, Rook, Knight, Bishop, Queen, King

class Board():
    def __init__(self):
        self.grid = [[None for i in range(8)] for j in range(8)]
    
    def setup_pieces(self):
        for i in range(8):
            self.grid[1][i] = Pawn("black", (1, i))
            self.grid[6][i] = Pawn("white", (6, i))
            
        order = [Rook, Knight, Bishop, Queen, King, Bishop, Knight, Rook]
        for i, cls in enumerate(order):
            self.grid[0][i] = cls("black", (0, i))
            self.grid[7][i] = cls("white", (7, i))
            
    def find_king(self, color):
        for row, line in enumerate(self.grid):
            for col, piece in enumerate(line):
                if piece and piece.color == color and piece.symbol().endswith("K"):
                    return (row, col)
        return None

    def pieces_of_color(self, color):
        return [
            (piece, (r, c))
            for r, row in enumerate(self.grid)
            for c, piece in enumerate(row)
            if piece and piece.color == color
        ]

    def is_path_clear(self, start, end):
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
                    
    def is_in_check(self, color):
        king_pos = self.find_king(color)
        if not king_pos:
            return None

        enemy_color = "black" if color == "white" else "white"

        for piece, (r, c) in self.pieces_of_color(enemy_color):
            if piece.is_valid_move((r, c), king_pos, self.grid):
                return king_pos
        return None
    
    def is_checkmate(self, color):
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
