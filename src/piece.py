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
            if board[row][col] is not None:
                return False
            row += step_row
            col += step_col

        if target is None or target.color != self.color:
            return True
        
        
    
class Queen(Piece):
    def symbol(self):
        return f"{'w' if self.color == 'white' else 'b'}Q"
    
    def is_valid_move(self, start, end, board):
        from piece import Rook, Bishop
        
        temp_rook = Rook(self.color, start)
        temp_bishop = Bishop(self.color, start)
        
        return (
            temp_rook.is_valid_move(start, end, board) 
            or temp_bishop.is_valid_move(start, end, board)
        )

    
class King(Piece):
    def symbol(self):
        return f"{'w' if self.color == 'white' else 'b'}K"
    
    def is_valid_move(self, start, end, board):
        start_row, start_col = start
        end_row, end_col = end
        target = board[end_row][end_col]
        
        dr = abs(end_row - start_row)
        dc = abs(end_col - start_col)
        
        if dr <= 1 or dc <= 1:
            if target is None or target.color != self.color:
                return True
        
        return False
        