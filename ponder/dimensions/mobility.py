"""
Mobility Preference dimension.

Measures whether the player prefers moves that maximize piece mobility
and keep options open vs. moves that commit to specific plans.
"""

import chess

from ponder.dimensions.base import Dimension, DimensionResult
from ponder.position_analyzer import PositionAnalysis, PositionAnalyzer
from ponder.layers import count_legal_moves, count_piece_activity


class MobilityPreference(Dimension):
    """
    Measures whether the player prefers moves that maximize piece mobility
    and keep options open vs. moves that commit to specific plans.
    
    Positive values = prefers flexibility/mobility
    Negative values = prefers commitment/concrete action
    """
    
    @property
    def name(self) -> str:
        return "Mobility Preference"
    
    @property
    def description(self) -> str:
        return "Preference for keeping options open vs. making committal moves"
    
    def __init__(self, analyzer: PositionAnalyzer):
        self.analyzer = analyzer
    
    def _get_mobility_after_move(self, board: chess.Board, move: chess.Move) -> tuple[int, int]:
        """Get mobility metrics after making a move."""
        board_after = board.copy()
        board_after.push(move)
        
        # Mobility = legal moves for opponent (lower is better for us)
        opponent_mobility = count_legal_moves(board_after)
        
        # Our activity after the move
        our_color = not board_after.turn  # we just moved
        our_activity = count_piece_activity(board_after, our_color)
        
        return opponent_mobility, our_activity
    
    def calculate(
        self, 
        board: chess.Board, 
        analysis: PositionAnalysis
    ) -> DimensionResult | None:
        if not self.should_analyze(analysis):
            return None
        
        chosen = analysis.chosen_move
        alternatives = analysis.alternatives
        
        # Calculate mobility metrics for chosen move
        chosen_opp_mob, chosen_activity = self._get_mobility_after_move(board, chosen.move)
        
        # Calculate average mobility metrics for alternatives
        alt_opp_mob_total = 0
        alt_activity_total = 0
        
        for alt in alternatives:
            opp_mob, activity = self._get_mobility_after_move(board, alt.move)
            alt_opp_mob_total += opp_mob
            alt_activity_total += activity
        
        n_alts = len(alternatives)
        avg_alt_opp_mob = alt_opp_mob_total / n_alts
        avg_alt_activity = alt_activity_total / n_alts
        
        # Delta: how much more mobility-focused was the chosen move?
        activity_delta = chosen_activity - avg_alt_activity
        restriction_delta = avg_alt_opp_mob - chosen_opp_mob
        
        # Combined score weighted toward our activity
        mobility_delta = activity_delta * 0.7 + restriction_delta * 0.3
        
        # Confidence based on variance in alternatives
        confidence = min(1.0, n_alts / 4)
        
        # Reduce confidence if chosen move is clearly best/worst
        if chosen.score_cp is not None and alternatives:
            best_alt_score = max(a.score_for_comparison() for a in alternatives)
            score_gap = abs(chosen.score_for_comparison() - best_alt_score)
            if score_gap > 100:
                confidence *= 0.5
        
        return DimensionResult(
            value=mobility_delta,
            confidence=confidence,
            details={
                "chosen_activity": chosen_activity,
                "avg_alt_activity": avg_alt_activity,
                "chosen_opp_mobility": chosen_opp_mob,
                "avg_alt_opp_mobility": avg_alt_opp_mob,
                "activity_delta": activity_delta,
                "restriction_delta": restriction_delta,
                "num_alternatives": n_alts,
            }
        )
