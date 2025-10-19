class Piece:
    def __init__(self, color, position):
        self.color = color
        self.position = position
        
class Pawn(Piece):
    def symbol(self):
        return f"{'w' if self.color == 'white' else 'b'}P"
    
    def is_valid_move(self, start, end, board):
        start_row, start_col = start
        end_row, end_col = end
        direction = -1 if self.color == 'white' else 1
        is_first_move = start_row == 6 if self.color == 'white' else start_row == 1
        
        if end_row == start_row + direction and end_col == start_col:
            if board[end_row][end_col] is None:
                return True
        
        if is_first_move:
            mid_row = start_row + direction
            if end_row == start_row + 2 * direction and end_col == start_col:
                if board[mid_row][end_col] is None and board[end_row][end_col] is None:
                    return True
        
        if end_row == start_row + direction and abs(end_col - start_col) == 1:
            target = board[end_row][end_col]
            if target is not None and target.color != self.color:
                return True
        
        return False
    
class Rook(Piece):
    def symbol(self):
        return f"{'w' if self.color == 'white' else 'b'}R"
    
    def is_valid_move(self, start, end, board):
        start_row, start_col = start
        end_row, end_col = end
        target = board[end_row][end_col]
        
        if end_row != start_row and end_col != start_col:
            return False
                
        if end_row == start_row:
            if target is None or target.color != self.color:
                for i in range(min(start_col, end_col) + 1, max(start_col, end_col)):
                    if board[start_row][i] != None:
                        return False
                return True 
            return False
        
        if end_col == start_col:
            if target is None or target.color != self.color:
                for i in range(min(start_row, end_row) + 1, max(start_row, end_row)):
                    if board[i][start_col] != None:
                        return False
                return True 
            return False
    
class Knight(Piece):
    def symbol(self):
        return f"{'w' if self.color == 'white' else 'b'}N"
    
    def is_valid_move(self, start, end, board):
        start_row, start_col = start
        end_row, end_col = end
        target = board[end_row][end_col]
        
        dr, dc = abs(end_row - start_row), abs(end_col - start_col)
        
        if (dr, dc) in [(1, 2), (2, 1)]:
            if target is None or target.color != self.color:
                return True
        
        return False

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