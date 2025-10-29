# HolyChess

HolyChess is a minimal, educational chess application implemented in
Python using pygame. The project focuses on a clear separation between
game logic, piece movement rules and rendering. It implements standard
chess rules including castling, en-passant and pawn promotion.

## Educational AI Assistance

This project was developed with the assistance of AI tools for educational
purposes. The AI helped demonstrate clean code organization, proper
documentation practices, and maintainable software architecture patterns.
The goal was to learn from AI-suggested best practices while maintaining
full understanding and control of the implementation.

## Asset Attribution

All sprite and sound assets used in this project are sourced from the
[Lichess](https://github.com/lichess-org/lila/tree/master/public) project.
Special thanks to the Lichess team for sharing these high-quality resources.
All credits belong to their respective authors. The assets were instrumental
in creating an engaging chess interface.

## Features

- 8x8 chessboard with standard starting position
- Piece movement rules for Pawn, Rook, Knight, Bishop, Queen and King
- Castling, en-passant and pawn promotion support
- Simple pygame-based renderer with piece sprites and move highlighting

## Getting started

Requirements:

- Python 3.8+ (3.10+ recommended)
- pygame

Install dependencies (example using pip):

```powershell
python -m pip install -r requirements.txt
```

## Running the game

From the repository root run (PowerShell example):

```powershell
python src/main.py
```

## Notes

- Piece sprite assets are expected in ``assets/sprites/pieces`` using
 filenames like ``wK.png`` (white king) and ``bP.png`` (black pawn).
- Sounds are expected in ``assets/sounds`` (Move.ogg, Capture.ogg).
- The UI is intentionally minimal; the code is structured to be easy
 to extend or to use as an instructional example for chess engines.

## Contributing

Contributions, bug reports and small enhancements are welcome. Please
open an issue or submit a pull request with tests or a brief explanation
of the change.

## License

This project does not include a license file. If you plan to reuse or
redistribute it, add a LICENSE file with your preferred license.
