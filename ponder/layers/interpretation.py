"""
Layer 5: Interpretation

Generates natural language insights from cognitive profiles.
Designed to be extensible - add new archetypes, rules, and insight types easily.
"""

from dataclasses import dataclass, field
from enum import Enum
from typing import Callable


# =============================================================================
# DATA STRUCTURES
# =============================================================================

@dataclass
class Insight:
    """A single interpretive insight about a player's profile."""
    category: str           # "archetype", "dimension", "cross_dimension", "suggestion"
    importance: float       # 0-1, higher = more significant
    title: str              # Short label
    description: str        # Full explanation
    evidence: dict = field(default_factory=dict)  # Supporting data
    dimensions: list = field(default_factory=list)  # Which dimensions support this


class Archetype(Enum):
    """Recognized player archetypes based on dimension patterns."""
    TACTICIAN = "tactician"
    POSITIONAL = "positional"
    AGGRESSIVE = "aggressive"
    SOLID = "solid"
    UNIVERSAL = "universal"
    PRACTICAL = "practical"
    UNKNOWN = "unknown"


ARCHETYPE_DESCRIPTIONS = {
    Archetype.TACTICIAN: "Tactical player who thrives in sharp, complex positions",
    Archetype.POSITIONAL: "Positional player who values structure and long-term advantages",
    Archetype.AGGRESSIVE: "Aggressive attacker who prioritizes initiative and king attacks",
    Archetype.SOLID: "Solid defender who minimizes risk and maintains material",
    Archetype.UNIVERSAL: "Universal player with balanced, adaptable style",
    Archetype.PRACTICAL: "Practical player who sets problems and exploits opponent errors",
    Archetype.UNKNOWN: "Profile doesn't match known archetypes",
}


# =============================================================================
# ARCHETYPE DETECTION
# =============================================================================

def detect_archetype(dimensions: dict[str, float]) -> tuple[Archetype, float]:
    """
    Detect the closest archetype based on dimension values.
    
    Returns (archetype, confidence) where confidence is 0-1.
    """
    material = dimensions.get("Material Preference", 0)
    mobility = dimensions.get("Mobility Preference", 0)
    tension = dimensions.get("Tension Preference", 0)
    risk = dimensions.get("Risk Preference", 0)
    initiative = dimensions.get("Initiative Preference", 0)
    hope = dimensions.get("Hope/Deception Preference", 0)
    structure = dimensions.get("Structural Soundness", 0)
    
    # Score each archetype based on how well dimensions match
    scores = {}
    
    # Tactician: high tension, high risk, high initiative
    scores[Archetype.TACTICIAN] = (
        (tension * 0.3) + (risk * 0.3) + (initiative * 0.3) - (structure * 0.1)
    )
    
    # Positional: high structure, low risk, positive mobility
    scores[Archetype.POSITIONAL] = (
        (structure * 0.4) + (mobility * 0.2) - (risk * 0.2) - (tension * 0.2)
    )
    
    # Aggressive: high initiative, high risk, negative material (willing to sac)
    scores[Archetype.AGGRESSIVE] = (
        (initiative * 0.4) + (risk * 0.3) - (material * 0.2) + (tension * 0.1)
    )
    
    # Solid: high material, low risk, positive structure
    scores[Archetype.SOLID] = (
        (material * 0.4) - (risk * 0.3) + (structure * 0.2) - (tension * 0.1)
    )
    
    # Universal: everything near zero (balanced)
    balance_penalty = (
        abs(material) + abs(mobility) + abs(tension) + 
        abs(risk) + abs(initiative) + abs(structure)
    ) / 6
    scores[Archetype.UNIVERSAL] = 0.5 - balance_penalty
    
    # Practical: high hope/deception, moderate other dimensions
    scores[Archetype.PRACTICAL] = (
        (hope * 0.5) + (tension * 0.1) - (structure * 0.1)
    )
    
    # Find best match
    best_archetype = max(scores, key=scores.get)
    best_score = scores[best_archetype]
    
    # Convert score to confidence (0-1)
    # Scores typically range from -1 to 1, so we normalize
    confidence = min(1.0, max(0.0, (best_score + 0.5) / 1.0))
    
    # If confidence is too low, return unknown
    if confidence < 0.3:
        return Archetype.UNKNOWN, confidence
    
    return best_archetype, confidence


# =============================================================================
# DIMENSION INTERPRETATION
# =============================================================================

# Interpretation templates for each dimension
DIMENSION_INTERPRETATIONS = {
    "Material Preference": {
        "high": "You prioritize material retention and tend to avoid sacrifices unless clearly winning",
        "low": "You're willing to sacrifice material for positional or tactical compensation",
        "neutral": "You have a balanced approach to material decisions",
    },
    "Mobility Preference": {
        "high": "You prefer flexible positions that keep multiple plans available",
        "low": "You're comfortable making committal moves that narrow future options",
        "neutral": "You balance flexibility with concrete action",
    },
    "Tension Preference": {
        "high": "You maintain tension and complexity rather than resolving positions",
        "low": "You tend to simplify and resolve tension when possible",
        "neutral": "You handle tension based on position requirements",
    },
    "Risk Preference": {
        "high": "You gravitate toward sharp, double-edged positions",
        "low": "You prefer stable, low-risk positions",
        "neutral": "You accept tactical complications when warranted",
    },
    "Initiative Preference": {
        "high": "You prioritize forcing moves and maintaining pressure",
        "low": "You prefer quiet improvements over forcing play",
        "neutral": "You balance forcing moves with positional play",
    },
    "Hope/Deception Preference": {
        "high": "You set practical problems that rely on opponent errors",
        "low": "You play objectively, trusting in position quality",
        "neutral": "You mix objective play with practical considerations",
    },
    "Structural Soundness": {
        "high": "You prioritize healthy pawn structure over dynamic factors",
        "low": "You accept structural damage for compensation",
        "neutral": "You evaluate structure contextually",
    },
}


def interpret_dimension(name: str, value: float, std: float = None) -> Insight:
    """Generate an insight for a single dimension."""
    templates = DIMENSION_INTERPRETATIONS.get(name, {
        "high": f"Above average {name}",
        "low": f"Below average {name}",
        "neutral": f"Neutral {name}",
    })
    
    if value > 0.3:
        level = "high"
        title = f"High {name}"
    elif value < -0.3:
        level = "low"
        title = f"Low {name}"
    else:
        level = "neutral"
        title = f"Balanced {name}"
    
    # Importance based on deviation from neutral
    importance = min(1.0, abs(value) / 1.0)
    
    description = templates[level]
    
    # Add consistency note if we have std
    if std is not None and std > 1.5:
        description += " (though with high variance - your approach varies significantly)"
    
    return Insight(
        category="dimension",
        importance=importance,
        title=title,
        description=description,
        evidence={"mean": value, "std": std},
        dimensions=[name],
    )


# =============================================================================
# CROSS-DIMENSION RULES
# =============================================================================

@dataclass
class CrossDimensionRule:
    """A rule that detects patterns across multiple dimensions."""
    name: str
    dimensions: list[str]
    condition: Callable[[dict], bool]
    insight_title: str
    insight_description: str
    importance: float = 0.7


# Define cross-dimension rules
CROSS_DIMENSION_RULES = [
    CrossDimensionRule(
        name="controlled_aggression",
        dimensions=["Initiative Preference", "Risk Preference"],
        condition=lambda d: d.get("Initiative Preference", 0) > 0.3 and d.get("Risk Preference", 0) < 0.1,
        insight_title="Controlled Aggression",
        insight_description="High initiative with low risk suggests you prefer forcing moves that maintain control rather than speculative attacks",
        importance=0.8,
    ),
    CrossDimensionRule(
        name="material_structure_conflict",
        dimensions=["Material Preference", "Structural Soundness"],
        condition=lambda d: d.get("Material Preference", 0) < -0.3 and d.get("Structural Soundness", 0) > 0.3,
        insight_title="Material-Structure Tradeoff",
        insight_description="You're willing to sacrifice material but protective of pawn structure - you value positional compensation over material",
        importance=0.7,
    ),
    CrossDimensionRule(
        name="simplifier",
        dimensions=["Tension Preference", "Risk Preference", "Material Preference"],
        condition=lambda d: d.get("Tension Preference", 0) < -0.3 and d.get("Risk Preference", 0) < 0 and d.get("Material Preference", 0) > 0,
        insight_title="Strategic Simplifier",
        insight_description="You prefer to reduce complexity, minimize risk, and maintain material - classic technical style",
        importance=0.8,
    ),
    CrossDimensionRule(
        name="chaos_creator",
        dimensions=["Tension Preference", "Risk Preference", "Initiative Preference"],
        condition=lambda d: d.get("Tension Preference", 0) > 0.3 and d.get("Risk Preference", 0) > 0.3,
        insight_title="Chaos Creator",
        insight_description="You thrive in complex, high-risk positions - you create problems for opponents through complications",
        importance=0.8,
    ),
    CrossDimensionRule(
        name="practical_optimizer",
        dimensions=["Hope/Deception Preference", "Risk Preference"],
        condition=lambda d: d.get("Hope/Deception Preference", 0) > 0.5 and d.get("Risk Preference", 0) < 0.3,
        insight_title="Practical Optimizer",
        insight_description="You set practical problems while keeping risk manageable - effective against lower-rated opponents",
        importance=0.7,
    ),
    CrossDimensionRule(
        name="principled_player",
        dimensions=["Hope/Deception Preference", "Structural Soundness"],
        condition=lambda d: d.get("Hope/Deception Preference", 0) < -0.2 and d.get("Structural Soundness", 0) > 0.2,
        insight_title="Principled Player",
        insight_description="You play objectively with sound structure - your game improves against stronger opposition",
        importance=0.7,
    ),
    CrossDimensionRule(
        name="dynamic_compensator",
        dimensions=["Material Preference", "Initiative Preference", "Mobility Preference"],
        condition=lambda d: d.get("Material Preference", 0) < -0.2 and d.get("Initiative Preference", 0) > 0.2 and d.get("Mobility Preference", 0) > 0.2,
        insight_title="Dynamic Compensator",
        insight_description="You sacrifice material for activity and initiative - you understand dynamic piece play",
        importance=0.75,
    ),
    CrossDimensionRule(
        name="fortress_builder",
        dimensions=["Material Preference", "Structural Soundness", "Tension Preference"],
        condition=lambda d: d.get("Material Preference", 0) > 0.3 and d.get("Structural Soundness", 0) > 0.2 and d.get("Tension Preference", 0) < 0,
        insight_title="Fortress Builder",
        insight_description="You accumulate material, maintain structure, and simplify - you excel in technical positions",
        importance=0.75,
    ),
]


def check_cross_dimension_rules(dimensions: dict[str, float]) -> list[Insight]:
    """Check all cross-dimension rules and return matching insights."""
    insights = []
    
    for rule in CROSS_DIMENSION_RULES:
        try:
            if rule.condition(dimensions):
                insights.append(Insight(
                    category="cross_dimension",
                    importance=rule.importance,
                    title=rule.insight_title,
                    description=rule.insight_description,
                    evidence={dim: dimensions.get(dim, 0) for dim in rule.dimensions},
                    dimensions=rule.dimensions,
                ))
        except Exception:
            continue  # Skip rules that fail
    
    return insights


# =============================================================================
# SUGGESTION GENERATION
# =============================================================================

SUGGESTIONS = [
    {
        "condition": lambda d: d.get("Tension Preference", 0) < -0.5,
        "title": "Consider Maintaining Tension",
        "description": "Your tendency to simplify may cause you to release tension prematurely. In positions where you have an advantage, maintaining complexity can increase winning chances.",
    },
    {
        "condition": lambda d: d.get("Hope/Deception Preference", 0) > 0.8,
        "title": "Strengthen Objective Play",
        "description": "High reliance on practical tricks may backfire against stronger opponents. Consider developing your ability to play objectively best moves.",
    },
    {
        "condition": lambda d: d.get("Risk Preference", 0) < -0.5,
        "title": "Embrace Calculated Risk",
        "description": "Your risk aversion may cause you to miss dynamic opportunities. Practice evaluating sharp positions to expand your comfort zone.",
    },
    {
        "condition": lambda d: d.get("Initiative Preference", 0) < -0.3 and d.get("Material Preference", 0) > 0.3,
        "title": "Convert Material Actively",
        "description": "You retain material but may lack urgency in converting advantages. Active piece play often matters more than extra pawns.",
    },
    {
        "condition": lambda d: d.get("Structural Soundness", 0) < -0.5,
        "title": "Study Pawn Structure",
        "description": "Accepting structural damage frequently may create long-term weaknesses. Understanding when structure matters can improve endgame prospects.",
    },
    {
        "condition": lambda d: d.get("Mobility Preference", 0) < -0.5,
        "title": "Keep Options Open",
        "description": "Your committal move choices may limit flexibility. In unclear positions, maintaining multiple plans can be stronger than forcing one.",
    },
]


def generate_suggestions(dimensions: dict[str, float]) -> list[Insight]:
    """Generate actionable suggestions based on profile."""
    insights = []
    
    for suggestion in SUGGESTIONS:
        try:
            if suggestion["condition"](dimensions):
                insights.append(Insight(
                    category="suggestion",
                    importance=0.6,
                    title=suggestion["title"],
                    description=suggestion["description"],
                    dimensions=[],
                ))
        except Exception:
            continue
    
    return insights


# =============================================================================
# MAIN GENERATOR
# =============================================================================

class InsightGenerator:
    """
    Generates insights from a player profile.
    
    Extensible: add new rules, archetypes, or insight types by modifying
    the module-level constants or subclassing this generator.
    """
    
    def __init__(self):
        self.cross_rules = CROSS_DIMENSION_RULES
        self.suggestions = SUGGESTIONS
    
    def generate(self, profile_summary: dict) -> list[Insight]:
        """
        Generate all insights for a profile.
        
        Args:
            profile_summary: Dict with 'dimensions' key containing
                             {dimension_name: {"mean": float, "std": float}}
        
        Returns:
            List of Insight objects, sorted by importance
        """
        insights = []
        
        # Extract dimension means
        dim_data = profile_summary.get("dimensions", {})
        dimensions = {
            name: data.get("mean", 0) 
            for name, data in dim_data.items() 
            if data.get("mean") is not None
        }
        
        if not dimensions:
            return []
        
        # 1. Archetype detection
        archetype, confidence = detect_archetype(dimensions)
        if archetype != Archetype.UNKNOWN:
            insights.append(Insight(
                category="archetype",
                importance=0.9,
                title=f"Player Type: {archetype.value.title()}",
                description=ARCHETYPE_DESCRIPTIONS[archetype],
                evidence={"confidence": confidence},
                dimensions=list(dimensions.keys()),
            ))
        
        # 2. Individual dimension insights (only for notable ones)
        for name, data in dim_data.items():
            mean = data.get("mean")
            std = data.get("std")
            if mean is not None and abs(mean) > 0.25:  # Only notable dimensions
                insight = interpret_dimension(name, mean, std)
                insights.append(insight)
        
        # 3. Cross-dimension patterns
        cross_insights = check_cross_dimension_rules(dimensions)
        insights.extend(cross_insights)
        
        # 4. Suggestions
        suggestion_insights = generate_suggestions(dimensions)
        insights.extend(suggestion_insights)
        
        # Sort by importance
        insights.sort(key=lambda x: x.importance, reverse=True)
        
        return insights
    
    def generate_text_summary(self, profile_summary: dict) -> str:
        """Generate a text summary of insights."""
        insights = self.generate(profile_summary)
        
        if not insights:
            return "Insufficient data for interpretation."
        
        lines = []
        
        # Group by category
        archetypes = [i for i in insights if i.category == "archetype"]
        dimensions = [i for i in insights if i.category == "dimension"]
        cross = [i for i in insights if i.category == "cross_dimension"]
        suggestions = [i for i in insights if i.category == "suggestion"]
        
        if archetypes:
            lines.append("=== Player Profile ===")
            for insight in archetypes:
                lines.append(f"{insight.title}")
                lines.append(f"  {insight.description}")
            lines.append("")
        
        if dimensions:
            lines.append("=== Key Characteristics ===")
            for insight in dimensions[:5]:  # Top 5
                lines.append(f"* {insight.title}: {insight.description}")
            lines.append("")
        
        if cross:
            lines.append("=== Pattern Insights ===")
            for insight in cross[:3]:  # Top 3
                lines.append(f"* {insight.title}")
                lines.append(f"  {insight.description}")
            lines.append("")
        
        if suggestions:
            lines.append("=== Suggestions for Improvement ===")
            for insight in suggestions[:2]:  # Top 2
                lines.append(f"* {insight.title}")
                lines.append(f"  {insight.description}")
        
        return "\n".join(lines)
