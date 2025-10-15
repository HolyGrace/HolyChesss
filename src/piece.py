class Piece:
    def __init__(self, color, position):
        self.color = color
        self.position = position
        
class Pawn(Piece):
    def symbol(self):
        return f"{'w' if self.color == 'white' else 'b'}P"
    
    def is_valid_move(self, start, end, board):
        pass
    
class Rook(Piece):
    def symbol(self):
        return f"{'w' if self.color == 'white' else 'b'}R"
    
    def is_valid_move(self, start, end, board):
        pass
    
class Knight(Piece):
    def symbol(self):
        return f"{'w' if self.color == 'white' else 'b'}N"
    
    def is_valid_move(self, start, end, board):
        pass

class Bishop(Piece):
    def symbol(self):
        return f"{'w' if self.color == 'white' else 'b'}B"
    
    def is_valid_move(self, start, end, board):
        pass
    
class Queen(Piece):
    def symbol(self):
        return f"{'w' if self.color == 'white' else 'b'}Q"
    
    def is_valid_move(self, start, end, board):
        pass
    
class King(Piece):
    def symbol(self):
        return f"{'w' if self.color == 'white' else 'b'}K"
    
    def is_valid_move(self, start, end, board):
        pass