"""
Risk Preference dimension.

Measures whether the player prefers moves with higher outcome variance
(sharp, double-edged positions) vs. safe, solid moves.
"""

import chess

from ponder.dimensions.base import Dimension, DimensionResult
from ponder.position_analyzer import PositionAnalysis, PositionAnalyzer
from ponder.layers import estimate_position_volatility, count_pieces


class RiskPreference(Dimension):
    """
    Measures whether the player prefers moves with higher outcome variance
    (sharp, double-edged positions) vs. safe, solid moves.
    
    Positive values = risk-seeking (prefers volatile positions)
    Negative values = risk-averse (prefers stable positions)
    """
    
    @property
    def name(self) -> str:
        return "Risk Preference"
    
    @property
    def description(self) -> str:
        return "Preference for volatile vs. stable positions"
    
    def __init__(self, analyzer: PositionAnalyzer):
        self.analyzer = analyzer
    
    def _get_move_sharpness(self, board: chess.Board, move: chess.Move) -> float:
        """
        Estimate how sharp/risky a move is:
        - Sacrifices are sharp
        - Moves toward enemy king are sharp
        - Quiet retreats are safe
        """
        sharpness = 0.0
        
        piece = board.piece_at(move.from_square)
        if piece is None:
            return 0.0
        
        # Captures are sharper
        if board.is_capture(move):
            sharpness += 0.5
        
        # Checks are sharper
        board_after = board.copy()
        board_after.push(move)
        if board_after.is_check():
            sharpness += 0.8
        
        # Moving toward enemy king is sharper
        enemy_king = board.king(not piece.color)
        if enemy_king is not None:
            dist_before = chess.square_distance(move.from_square, enemy_king)
            dist_after = chess.square_distance(move.to_square, enemy_king)
            if dist_after < dist_before:
                sharpness += 0.3
        
        # Pawn pushes toward promotion are committal/risky
        if piece.piece_type == chess.PAWN:
            rank = chess.square_rank(move.to_square)
            if piece.color == chess.WHITE and rank >= 5:
                sharpness += 0.2 * (rank - 4)
            elif piece.color == chess.BLACK and rank <= 2:
                sharpness += 0.2 * (3 - rank)
        
        # Add position volatility after move
        sharpness += estimate_position_volatility(board_after) * 0.1
        
        return sharpness
    
    def calculate(
        self, 
        board: chess.Board, 
        analysis: PositionAnalysis
    ) -> DimensionResult | None:
        if not self.should_analyze(analysis):
            return None
        
        chosen = analysis.chosen_move
        alternatives = analysis.alternatives
        
        # Calculate sharpness for chosen move
        chosen_sharpness = self._get_move_sharpness(board, chosen.move)
        
        # Calculate average sharpness for alternatives
        alt_sharpness = [
            self._get_move_sharpness(board, alt.move) 
            for alt in alternatives
        ]
        avg_alt_sharpness = sum(alt_sharpness) / len(alt_sharpness)
        
        # Delta: positive means chose riskier move
        risk_delta = chosen_sharpness - avg_alt_sharpness
        
        # Confidence based on sharpness variance
        sharpness_range = max(alt_sharpness) - min(alt_sharpness) if len(alt_sharpness) > 1 else 0
        confidence = min(1.0, 0.3 + sharpness_range * 0.5)
        
        return DimensionResult(
            value=risk_delta,
            confidence=confidence,
            details={
                "chosen_sharpness": chosen_sharpness,
                "avg_alt_sharpness": avg_alt_sharpness,
                "sharpness_delta": risk_delta,
                "is_check": chosen.is_check,
                "is_capture": chosen.is_capture,
            }
        )
