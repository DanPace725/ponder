"""
PGN file parsing and game data extraction.

Handles loading chess games from PGN files and extracting metadata
and move sequences for analysis.
"""

import chess.pgn
from pathlib import Path
from dataclasses import dataclass
from typing import Iterator


@dataclass
class GameMetadata:
    """Metadata extracted from PGN headers."""
    white: str
    black: str
    result: str
    event: str
    date: str
    white_elo: int | None
    black_elo: int | None


@dataclass
class GameData:
    """A parsed chess game with metadata and move access."""
    metadata: GameMetadata
    game: chess.pgn.Game
    
    def positions(self) -> Iterator[tuple[chess.Board, chess.Move]]:
        """Yield (position_before_move, move_played) for each move in the game."""
        board = self.game.board()
        for move in self.game.mainline_moves():
            yield board.copy(), move
            board.push(move)
    
    def white_positions(self) -> Iterator[tuple[chess.Board, chess.Move]]:
        """Yield positions where White moved."""
        for i, (board, move) in enumerate(self.positions()):
            if i % 2 == 0:
                yield board, move
    
    def black_positions(self) -> Iterator[tuple[chess.Board, chess.Move]]:
        """Yield positions where Black moved."""
        for i, (board, move) in enumerate(self.positions()):
            if i % 2 == 1:
                yield board, move


# Alias for backward compatibility
ParsedGame = GameData


def parse_elo(headers: chess.pgn.Headers, key: str) -> int | None:
    """Parse an ELO rating from PGN headers."""
    val = headers.get(key, "")
    if val and val != "?":
        try:
            return int(val)
        except ValueError:
            return None
    return None


def load_games(pgn_path: str | Path) -> Iterator[GameData]:
    """Load all games from a PGN file."""
    pgn_path = Path(pgn_path)
    
    with open(pgn_path, encoding="utf-8", errors="replace") as f:
        while True:
            game = chess.pgn.read_game(f)
            if game is None:
                break
            
            headers = game.headers
            metadata = GameMetadata(
                white=headers.get("White", "Unknown"),
                black=headers.get("Black", "Unknown"),
                result=headers.get("Result", "*"),
                event=headers.get("Event", ""),
                date=headers.get("Date", ""),
                white_elo=parse_elo(headers, "WhiteElo"),
                black_elo=parse_elo(headers, "BlackElo"),
            )
            
            yield GameData(metadata=metadata, game=game)


def load_single_game(pgn_path: str | Path) -> GameData | None:
    """Load just the first game from a PGN file."""
    for game in load_games(pgn_path):
        return game
    return None
