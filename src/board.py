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
                    
    def is_in_check(self, color):
        king_pos = None
        for i in range(8):
            for j in range(8):
                piece = self.grid[i][j]
                if piece and piece.color == color and piece.symbol() == f"{'w' if color == 'white' else 'b'}K":
                    king_pos = (i, j)
                    break
            if king_pos:
                break
        
        enemy_color = "black" if color == "white" else "white"
        
        for i in range(8):
            for j in range(8):
                piece = self.grid[i][j]
                if piece and piece.color == enemy_color:
                    if piece.is_valid_move((i, j), king_pos, self.grid):
                        return True
                    
        return False
    