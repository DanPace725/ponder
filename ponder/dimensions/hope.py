"""
Hope/Deception Preference dimension.

Measures whether the player sets practical problems that bet on opponent
error (hope chess / trappy play) vs. playing objectively best moves.
"""

import chess

from ponder.dimensions.base import Dimension, DimensionResult
from ponder.position_analyzer import PositionAnalysis, PositionAnalyzer
from ponder.layers import count_legal_moves, count_pieces


class HopePreference(Dimension):
    """
    Measures whether the player sets practical problems that bet on opponent
    error (hope chess / trappy play) vs. playing objectively best moves.
    
    Positive values = prefers tricky/trappy moves
    Negative values = prefers clean/objective moves
    """
    
    @property
    def name(self) -> str:
        return "Hope/Deception Preference"
    
    @property
    def description(self) -> str:
        return "Preference for tricky moves vs. objectively clean play"
    
    def __init__(self, analyzer: PositionAnalyzer):
        self.analyzer = analyzer
    
    def _creates_trap(self, board: chess.Board, move: chess.Move) -> float:
        """
        Estimate if move creates a trap (natural-looking bad move exists).
        """
        board_after = board.copy()
        board_after.push(move)
        
        if board_after.is_game_over():
            return 0.0
        
        trap_score = 0.0
        
        # Checks can set up discovered attacks
        if board_after.is_check():
            trap_score += 0.3
        
        # Moves that hang a piece might be gambits/traps
        piece = board.piece_at(move.from_square)
        if piece:
            if board_after.is_attacked_by(not piece.color, move.to_square):
                defenders = len(board_after.attackers(piece.color, move.to_square))
                attackers = len(board_after.attackers(not piece.color, move.to_square))
                if attackers > defenders:
                    trap_score += 0.5
        
        return trap_score
    
    def _move_complexity(self, board: chess.Board, move: chess.Move) -> float:
        """Estimate how complex/confusing the resulting position is."""
        board_after = board.copy()
        board_after.push(move)
        
        complexity = 0.0
        
        # More legal moves = more complex decision
        opp_moves = count_legal_moves(board_after)
        complexity += min(opp_moves / 30.0, 1.0) * 0.5
        
        # More pieces = more tactics
        piece_count = count_pieces(board_after)
        if piece_count > 20:
            complexity += 0.3
        
        return complexity
    
    def calculate(
        self, 
        board: chess.Board, 
        analysis: PositionAnalysis
    ) -> DimensionResult | None:
        if not self.should_analyze(analysis):
            return None
        
        chosen = analysis.chosen_move
        alternatives = analysis.alternatives
        
        # Score for chosen move
        chosen_trap = self._creates_trap(board, chosen.move)
        chosen_complexity = self._move_complexity(board, chosen.move)
        chosen_practical = chosen_trap + chosen_complexity
        
        # Check if chosen move is objectively worse but practically tricky
        chosen_score = chosen.score_for_comparison()
        best_score = max(a.score_for_comparison() for a in alternatives)
        
        # If chose objectively worse move, that's hope chess
        objective_sacrifice = (best_score - chosen_score) / 100.0
        
        # Combine: trap value + complexity + objective sacrifice
        hope_score = chosen_practical + max(0, objective_sacrifice) * 0.5
        
        # Average for alternatives
        alt_scores = []
        for alt in alternatives:
            alt_trap = self._creates_trap(board, alt.move)
            alt_complexity = self._move_complexity(board, alt.move)
            alt_scores.append(alt_trap + alt_complexity)
        
        avg_alt_practical = sum(alt_scores) / len(alt_scores)
        
        # Delta
        hope_delta = hope_score - avg_alt_practical
        
        # Confidence
        confidence = 0.4
        if objective_sacrifice > 0.3:
            confidence += 0.3
        
        return DimensionResult(
            value=hope_delta,
            confidence=confidence,
            details={
                "chosen_trap_score": chosen_trap,
                "chosen_complexity": chosen_complexity,
                "objective_sacrifice_pawns": objective_sacrifice,
                "avg_alt_practical": avg_alt_practical,
            }
        )
