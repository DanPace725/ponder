"""
Structural Soundness dimension.

Measures whether the player prefers structurally sound positions
(healthy pawn structure, good piece placement) vs. accepting 
structural weaknesses for dynamic compensation.
"""

import chess

from ponder.dimensions.base import Dimension, DimensionResult
from ponder.position_analyzer import PositionAnalysis, PositionAnalyzer
from ponder.layers import (
    pawn_structure_score,
    count_doubled_pawns,
    count_isolated_pawns,
)


class StructuralSoundness(Dimension):
    """
    Measures whether the player prefers structurally sound positions
    (healthy pawn structure, good piece placement) vs. accepting 
    structural weaknesses for dynamic compensation.
    
    Positive values = prefers structural soundness
    Negative values = accepts structural damage for compensation
    """
    
    @property
    def name(self) -> str:
        return "Structural Soundness"
    
    @property
    def description(self) -> str:
        return "Preference for sound structure vs. accepting weaknesses"
    
    def __init__(self, analyzer: PositionAnalyzer):
        self.analyzer = analyzer
    
    def calculate(
        self, 
        board: chess.Board, 
        analysis: PositionAnalysis
    ) -> DimensionResult | None:
        if not self.should_analyze(analysis):
            return None
        
        chosen = analysis.chosen_move
        alternatives = analysis.alternatives
        moving_color = board.turn
        
        # Get structure after chosen move
        board_after_chosen = board.copy()
        board_after_chosen.push(chosen.move)
        chosen_structure = pawn_structure_score(board_after_chosen, moving_color)
        
        # Get average structure for alternatives
        alt_structures = []
        for alt in alternatives:
            board_after = board.copy()
            board_after.push(alt.move)
            alt_structures.append(pawn_structure_score(board_after, moving_color))
        
        avg_alt_structure = sum(alt_structures) / len(alt_structures)
        
        # Delta: positive means chose better structure
        structure_delta = chosen_structure - avg_alt_structure
        
        # Check if this was a pawn move
        piece = board.piece_at(chosen.move.from_square)
        is_pawn_move = piece and piece.piece_type == chess.PAWN
        
        # Confidence based on relevance
        confidence = 0.4
        if is_pawn_move:
            confidence += 0.3
        if abs(structure_delta) > 0.5:
            confidence += 0.2
        
        return DimensionResult(
            value=structure_delta,
            confidence=min(1.0, confidence),
            details={
                "chosen_structure": chosen_structure,
                "avg_alt_structure": avg_alt_structure,
                "structure_delta": structure_delta,
                "is_pawn_move": is_pawn_move,
                "doubled_after": count_doubled_pawns(board_after_chosen, moving_color),
                "isolated_after": count_isolated_pawns(board_after_chosen, moving_color),
            }
        )
