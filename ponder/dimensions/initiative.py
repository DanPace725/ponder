"""
Initiative Preference dimension.

Measures whether the player prefers forcing moves (checks, captures, 
threats) vs. quiet improving moves.
"""

import chess

from ponder.dimensions.base import Dimension, DimensionResult
from ponder.position_analyzer import PositionAnalysis, PositionAnalyzer
from ponder.layers import count_threats, count_legal_moves


class InitiativePreference(Dimension):
    """
    Measures whether the player prefers forcing moves (checks, captures, 
    threats) vs. quiet improving moves.
    
    Positive values = prefers initiative/forcing play
    Negative values = prefers quiet improvements
    """
    
    @property
    def name(self) -> str:
        return "Initiative Preference"
    
    @property
    def description(self) -> str:
        return "Preference for forcing moves vs. quiet improvements"
    
    def __init__(self, analyzer: PositionAnalyzer):
        self.analyzer = analyzer
    
    def _get_initiative_score(self, board: chess.Board, move: chess.Move) -> float:
        """Score how forcing/initiative-seizing a move is."""
        score = 0.0
        
        board_after = board.copy()
        moving_color = board.turn
        board_after.push(move)
        
        # Checks are very forcing
        if board_after.is_check():
            score += 2.0
        
        # Captures are forcing
        if board.is_capture(move):
            score += 1.0
            if board_after.is_check():
                score += 0.5
        
        # Count new threats created
        threats_before = count_threats(board, moving_color)
        threats_after = count_threats(board_after, moving_color)
        new_threats = threats_after - threats_before
        score += new_threats * 0.5
        
        # Pawn promotion threats
        piece = board.piece_at(move.from_square)
        if piece and piece.piece_type == chess.PAWN:
            to_rank = chess.square_rank(move.to_square)
            if (piece.color == chess.WHITE and to_rank == 6) or \
               (piece.color == chess.BLACK and to_rank == 1):
                score += 0.8
        
        return score
    
    def calculate(
        self, 
        board: chess.Board, 
        analysis: PositionAnalysis
    ) -> DimensionResult | None:
        if not self.should_analyze(analysis):
            return None
        
        chosen = analysis.chosen_move
        alternatives = analysis.alternatives
        
        # Calculate initiative score for chosen move
        chosen_initiative = self._get_initiative_score(board, chosen.move)
        
        # Calculate average for alternatives
        alt_initiatives = [
            self._get_initiative_score(board, alt.move) 
            for alt in alternatives
        ]
        avg_alt_initiative = sum(alt_initiatives) / len(alt_initiatives)
        
        # Delta: positive means chose more forcing move
        initiative_delta = chosen_initiative - avg_alt_initiative
        
        # Confidence based on initiative variance
        init_range = max(alt_initiatives) - min(alt_initiatives) if len(alt_initiatives) > 1 else 0
        confidence = min(1.0, 0.3 + init_range * 0.3)
        
        return DimensionResult(
            value=initiative_delta,
            confidence=confidence,
            details={
                "chosen_initiative": chosen_initiative,
                "avg_alt_initiative": avg_alt_initiative,
                "is_check": chosen.is_check,
                "is_capture": chosen.is_capture,
            }
        )
