"""
Cognitive profile building from chess games.

Aggregates dimension calculations across moves and games to build
stable cognitive profiles for players.
"""

from dataclasses import dataclass, field
import numpy as np
from typing import Iterator, Callable
import chess

from ponder.game_parser import GameData, ParsedGame
from ponder.position_analyzer import PositionAnalyzer
from ponder.dimensions.base import Dimension, DimensionResult


# Progress callback type
ProgressCallback = Callable[[str], None]


@dataclass
class MoveProfile:
    """Profile data for a single move."""
    move_number: int
    move_uci: str
    fen: str
    dimension_results: dict[str, DimensionResult]


@dataclass
class GameProfile:
    """Profile data aggregated over a single game."""
    game_id: str
    player: str
    color: str
    moves: list[MoveProfile]
    
    def dimension_values(self, dimension_name: str) -> list[float]:
        """Get all values for a dimension across moves."""
        values = []
        for move in self.moves:
            if dimension_name in move.dimension_results:
                result = move.dimension_results[dimension_name]
                values.append(result.value)
        return values
    
    def dimension_mean(self, dimension_name: str) -> float | None:
        values = self.dimension_values(dimension_name)
        return float(np.mean(values)) if values else None
    
    def dimension_std(self, dimension_name: str) -> float | None:
        values = self.dimension_values(dimension_name)
        return float(np.std(values)) if len(values) > 1 else None


@dataclass
class PlayerProfile:
    """Aggregated profile across multiple games."""
    player: str
    games: list[GameProfile] = field(default_factory=list)
    
    def add_game(self, game: GameProfile):
        self.games.append(game)
    
    def all_dimension_values(self, dimension_name: str) -> list[float]:
        values = []
        for game in self.games:
            values.extend(game.dimension_values(dimension_name))
        return values
    
    def dimension_mean(self, dimension_name: str) -> float | None:
        values = self.all_dimension_values(dimension_name)
        return float(np.mean(values)) if values else None
    
    def dimension_std(self, dimension_name: str) -> float | None:
        values = self.all_dimension_values(dimension_name)
        return float(np.std(values)) if len(values) > 1 else None
    
    def summary(self, dimensions: list[Dimension]) -> dict:
        """Generate summary statistics."""
        return {
            "player": self.player,
            "games_analyzed": len(self.games),
            "total_moves": sum(len(g.moves) for g in self.games),
            "dimensions": {
                d.name: {
                    "mean": self.dimension_mean(d.name),
                    "std": self.dimension_std(d.name),
                    "n_samples": len(self.all_dimension_values(d.name)),
                }
                for d in dimensions
            }
        }


class ProfileBuilder:
    """Builds cognitive profiles from chess games."""
    
    def __init__(
        self, 
        analyzer: PositionAnalyzer, 
        dimensions: list[Dimension],
        progress_callback: ProgressCallback | None = None,
    ):
        self.analyzer = analyzer
        self.dimensions = dimensions
        self.progress = progress_callback or (lambda msg: None)
    
    def analyze_game(
        self, 
        game: GameData, 
        player: str | None = None,
        color: chess.Color | None = None,
    ) -> GameProfile:
        """
        Analyze a single game and build profile for specified player.
        
        If player/color not specified, analyzes White by default.
        """
        if color is None:
            if player:
                if player.lower() == game.metadata.white.lower():
                    color = chess.WHITE
                elif player.lower() == game.metadata.black.lower():
                    color = chess.BLACK
                else:
                    raise ValueError(f"Player {player} not found in game")
            else:
                color = chess.WHITE
                player = game.metadata.white
        else:
            player = game.metadata.white if color == chess.WHITE else game.metadata.black
        
        # Get positions for our player
        if color == chess.WHITE:
            positions = list(game.white_positions())
        else:
            positions = list(game.black_positions())
        
        total_moves = len(positions)
        moves = []
        for move_num, (board, chosen_move) in enumerate(positions, 1):
            self.progress(f"  Move {move_num}/{total_moves}: {chosen_move.uci()}")
            
            # Analyze position with engine
            analysis = self.analyzer.analyze_position(board, chosen_move)
            
            # Calculate each dimension
            dim_results = {}
            for dim in self.dimensions:
                result = dim.calculate(board, analysis)
                if result is not None:
                    dim_results[dim.name] = result
            
            if dim_results:  # Only include moves with at least one dimension result
                moves.append(MoveProfile(
                    move_number=move_num,
                    move_uci=chosen_move.uci(),
                    fen=board.fen(),
                    dimension_results=dim_results,
                ))
        
        game_id = f"{game.metadata.white}_vs_{game.metadata.black}_{game.metadata.date}"
        
        return GameProfile(
            game_id=game_id,
            player=player,
            color="White" if color == chess.WHITE else "Black",
            moves=moves,
        )
    
    def analyze_games(
        self,
        games: list[GameData],
        player: str,
    ) -> PlayerProfile:
        """Analyze multiple games for a single player."""
        profile = PlayerProfile(player=player)
        
        # Filter games where player participated
        player_games = []
        for game in games:
            is_white = player.lower() == game.metadata.white.lower()
            is_black = player.lower() == game.metadata.black.lower()
            if is_white or is_black:
                player_games.append((game, chess.WHITE if is_white else chess.BLACK))
        
        total_games = len(player_games)
        self.progress(f"Found {total_games} games for {player}")
        
        for i, (game, color) in enumerate(player_games, 1):
            opponent = game.metadata.black if color == chess.WHITE else game.metadata.white
            self.progress(f"\nGame {i}/{total_games}: vs {opponent}")
            
            game_profile = self.analyze_game(game, player, color)
            profile.add_game(game_profile)
            
            # Show running stats
            for dim in self.dimensions:
                mean = profile.dimension_mean(dim.name)
                if mean is not None:
                    self.progress(f"  Running {dim.name}: {mean:+.2f}")
        
        return profile
