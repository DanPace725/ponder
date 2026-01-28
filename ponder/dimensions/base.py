"""
Base classes for cognitive dimension calculators.
"""

from abc import ABC, abstractmethod
from dataclasses import dataclass
import chess

from ponder.position_analyzer import PositionAnalysis


@dataclass
class DimensionResult:
    """Result of calculating a dimension for a single position."""
    value: float  # The delta/preference value
    confidence: float  # How meaningful this measurement is (0-1)
    details: dict  # Dimension-specific details for debugging/display


class Dimension(ABC):
    """Base class for cognitive dimensions."""
    
    @property
    @abstractmethod
    def name(self) -> str:
        """Human-readable name of the dimension."""
        pass
    
    @property
    @abstractmethod
    def description(self) -> str:
        """Brief description of what this dimension measures."""
        pass
    
    @abstractmethod
    def calculate(
        self, 
        board: chess.Board, 
        analysis: PositionAnalysis
    ) -> DimensionResult | None:
        """
        Calculate the dimension value for a position.
        
        Returns None if the position is not suitable for measurement
        (e.g., forced move, insufficient alternatives).
        """
        pass
    
    def should_analyze(self, analysis: PositionAnalysis) -> bool:
        """Check if position is suitable for analysis."""
        # Skip forced moves
        if analysis.is_forced:
            return False
        # Need chosen move and alternatives
        if analysis.chosen_move is None:
            return False
        if len(analysis.alternatives) == 0:
            return False
        return True


# Alias for backward compatibility
DimensionCalculator = Dimension
