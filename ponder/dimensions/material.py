"""
Material Preference dimension.

Measures whether the player prefers moves that gain/preserve material
vs. moves that sacrifice material for other compensation.
"""

import chess

from ponder.dimensions.base import Dimension, DimensionResult
from ponder.position_analyzer import PositionAnalysis, PositionAnalyzer
from ponder.layers import material_balance


class MaterialPreference(Dimension):
    """
    Measures whether the player prefers moves that gain/preserve material
    vs. moves that sacrifice material for other compensation.
    
    Positive values = materialistic (prefers keeping/gaining material)
    Negative values = willing to sacrifice material for positional/tactical gains
    """
    
    @property
    def name(self) -> str:
        return "Material Preference"
    
    @property
    def description(self) -> str:
        return "Preference for material vs. sacrificing for compensation"
    
    def __init__(self, analyzer: PositionAnalyzer):
        self.analyzer = analyzer
    
    def _get_material_after_move(self, board: chess.Board, move: chess.Move) -> int:
        """Get material balance after making a move."""
        board_after = board.copy()
        perspective = board.turn
        board_after.push(move)
        return material_balance(board_after, perspective)
    
    def calculate(
        self, 
        board: chess.Board, 
        analysis: PositionAnalysis
    ) -> DimensionResult | None:
        if not self.should_analyze(analysis):
            return None
        
        chosen = analysis.chosen_move
        alternatives = analysis.alternatives
        
        # Calculate material after chosen move
        chosen_material = self._get_material_after_move(board, chosen.move)
        
        # Calculate average material for alternatives
        alt_materials = [self._get_material_after_move(board, alt.move) for alt in alternatives]
        avg_alt_material = sum(alt_materials) / len(alt_materials)
        
        # Delta: positive means chose higher material option
        material_delta = chosen_material - avg_alt_material
        
        # Normalize by scaling (100 cp = 1.0)
        normalized_delta = material_delta / 100.0
        
        # Confidence based on material difference variance
        material_variance = max(alt_materials) - min(alt_materials) if len(alt_materials) > 1 else 0
        confidence = min(1.0, material_variance / 200.0 + 0.3)
        
        # Check if this was a sacrifice situation
        is_sacrifice = chosen_material < avg_alt_material - 50
        
        return DimensionResult(
            value=normalized_delta,
            confidence=confidence,
            details={
                "chosen_material": chosen_material,
                "avg_alt_material": avg_alt_material,
                "material_delta_cp": material_delta,
                "is_sacrifice": is_sacrifice,
                "is_capture": chosen.is_capture,
            }
        )
