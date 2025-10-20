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
                    
    def same_color(self, piece1, piece2):
        return piece1 and piece2 and piece1.color == piece2.color