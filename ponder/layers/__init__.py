"""
Analysis layers for Ponder.

Layer 1 (Mechanical): Direct computations from board state
Layer 5 (Interpretation): Natural language insights from profiles
"""

from ponder.layers.mechanical import (
    # Constants
    PIECE_VALUES,
    PIECE_VALUES_SIMPLE,
    
    # Material
    count_material,
    material_balance,
    
    # Mobility
    count_legal_moves,
    count_piece_activity,
    
    # Tension
    count_tension_points,
    count_pieces,
    
    # King Safety
    count_king_zone_attackers,
    king_safety_score,
    estimate_position_volatility,
    
    # Pawn Structure
    count_doubled_pawns,
    count_isolated_pawns,
    count_backward_pawns,
    count_weak_squares,
    pawn_structure_score,
    
    # Threats
    count_threats,
)

from ponder.layers.interpretation import (
    Insight,
    Archetype,
    InsightGenerator,
    detect_archetype,
)

__all__ = [
    # L1 - Mechanical
    "PIECE_VALUES",
    "PIECE_VALUES_SIMPLE",
    "count_material",
    "material_balance",
    "count_legal_moves",
    "count_piece_activity",
    "count_tension_points",
    "count_pieces",
    "count_king_zone_attackers",
    "king_safety_score",
    "estimate_position_volatility",
    "count_doubled_pawns",
    "count_isolated_pawns",
    "count_backward_pawns",
    "count_weak_squares",
    "pawn_structure_score",
    "count_threats",
    # L5 - Interpretation
    "Insight",
    "Archetype",
    "InsightGenerator",
    "detect_archetype",
]
