"""
Cognitive dimension calculators.

Each dimension measures a specific aspect of decision-making preference,
calculated as deltas between chosen moves and alternatives.
"""

from ponder.dimensions.base import Dimension, DimensionResult, DimensionCalculator
from ponder.dimensions.mobility import MobilityPreference
from ponder.dimensions.material import MaterialPreference
from ponder.dimensions.tension import TensionPreference
from ponder.dimensions.risk import RiskPreference
from ponder.dimensions.initiative import InitiativePreference
from ponder.dimensions.hope import HopePreference
from ponder.dimensions.structure import StructuralSoundness

__all__ = [
    "Dimension",
    "DimensionResult",
    "DimensionCalculator",
    "MobilityPreference",
    "MaterialPreference", 
    "TensionPreference",
    "RiskPreference",
    "InitiativePreference",
    "HopePreference",
    "StructuralSoundness",
]
