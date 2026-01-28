"""
Ponder - Cognitive profiling through chess decision analysis.

Ponder extracts cognitive profiles from chess games by analyzing decision-making
patterns rather than move quality. Traditional chess analysis asks "was this move
good or bad?" — Ponder asks "what does this choice reveal about the decision-maker's
cognitive preferences?"

The key insight: We treat deviation from engine recommendations as *signal*
(preference), not *noise* (error).
"""

__version__ = "0.1.0"
__author__ = "Your Name"

from ponder.game_parser import load_games, load_single_game, GameData
from ponder.position_analyzer import PositionAnalyzer, PositionAnalysis, MoveAnalysis
from ponder.profile_builder import ProfileBuilder, PlayerProfile, GameProfile
from ponder.dimensions import (
    DimensionCalculator,
    MaterialPreference,
    MobilityPreference,
    TensionPreference,
    RiskPreference,
    InitiativePreference,
    HopePreference,
    StructuralSoundness,
)
from ponder.exporter import export_profile
from ponder.report_generator import generate_html_report, generate_report_from_file

__all__ = [
    # Version
    "__version__",
    # Game parsing
    "load_games",
    "load_single_game",
    "GameData",
    # Position analysis
    "PositionAnalyzer",
    "PositionAnalysis",
    "MoveAnalysis",
    # Profile building
    "ProfileBuilder",
    "PlayerProfile",
    "GameProfile",
    # Dimensions
    "DimensionCalculator",
    "MaterialPreference",
    "MobilityPreference",
    "TensionPreference",
    "RiskPreference",
    "InitiativePreference",
    "HopePreference",
    "StructuralSoundness",
    # Export
    "export_profile",
    "generate_html_report",
    "generate_report_from_file",
]
