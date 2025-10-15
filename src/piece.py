class Piece:
    def __init__(self, color, position):
        self.color = color
        self.position = position
        
class Pawn(Piece):
    def is_valid_move(self, start, end, board):
        pass
    
class Rook(Piece):
    def is_valid_move(self, start, end, board):
        pass
    
class Knight(Piece):
    def is_valid_move(self, start, end, board):
        pass

class Bishop(Piece):
    def is_valid_move(self, start, end, board):
        pass
    
class Queen(Piece):
    def is_valid_move(self, start, end, board):
        pass
    
class King(Piece):
    def is_valid_move(self, start, end, board):
        pass