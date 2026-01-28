"""
Tension Preference dimension.

Measures whether the player prefers to maintain tension (pieces attacking
each other, unresolved pawn chains) vs. resolving/simplifying positions.
"""

import chess

from ponder.dimensions.base import Dimension, DimensionResult
from ponder.position_analyzer import PositionAnalysis, PositionAnalyzer
from ponder.layers import count_tension_points, count_pieces


class TensionPreference(Dimension):
    """
    Measures whether the player prefers to maintain tension (pieces attacking
    each other, unresolved pawn chains) vs. resolving/simplifying positions.
    
    Positive values = prefers maintaining tension/complexity
    Negative values = prefers resolving tension/simplifying
    """
    
    @property
    def name(self) -> str:
        return "Tension Preference"
    
    @property
    def description(self) -> str:
        return "Preference for maintaining complexity vs. simplifying"
    
    def __init__(self, analyzer: PositionAnalyzer):
        self.analyzer = analyzer
    
    def _get_tension_after_move(self, board: chess.Board, move: chess.Move) -> tuple[int, int]:
        """Get tension and piece count after a move."""
        board_after = board.copy()
        board_after.push(move)
        return count_tension_points(board_after), count_pieces(board_after)
    
    def calculate(
        self, 
        board: chess.Board, 
        analysis: PositionAnalysis
    ) -> DimensionResult | None:
        if not self.should_analyze(analysis):
            return None
        
        chosen = analysis.chosen_move
        alternatives = analysis.alternatives
        
        # Get current tension
        current_tension = count_tension_points(board)
        current_pieces = count_pieces(board)
        
        # Calculate tension after chosen move
        chosen_tension, chosen_pieces = self._get_tension_after_move(board, chosen.move)
        
        # Calculate average tension for alternatives
        alt_tensions = []
        alt_pieces = []
        for alt in alternatives:
            t, p = self._get_tension_after_move(board, alt.move)
            alt_tensions.append(t)
            alt_pieces.append(p)
        
        avg_alt_tension = sum(alt_tensions) / len(alt_tensions)
        avg_alt_pieces = sum(alt_pieces) / len(alt_pieces)
        
        # Delta: positive means chose to maintain more tension
        tension_delta = chosen_tension - avg_alt_tension
        pieces_delta = chosen_pieces - avg_alt_pieces
        
        # Combined score
        combined_delta = tension_delta * 0.6 + pieces_delta * 0.4
        
        # Confidence based on tension variance
        tension_variance = max(alt_tensions) - min(alt_tensions) if len(alt_tensions) > 1 else 0
        confidence = min(1.0, 0.3 + tension_variance * 0.2)
        
        # Check if this was a simplifying move
        is_simplifying = chosen.is_capture and chosen_pieces < current_pieces
        
        return DimensionResult(
            value=combined_delta,
            confidence=confidence,
            details={
                "current_tension": current_tension,
                "chosen_tension": chosen_tension,
                "avg_alt_tension": avg_alt_tension,
                "tension_delta": tension_delta,
                "pieces_delta": pieces_delta,
                "is_simplifying": is_simplifying,
            }
        )
