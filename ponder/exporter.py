"""
Profile export functionality.

Exports cognitive profiles to JSON format for storage and sharing.
"""

import json
from pathlib import Path
from datetime import datetime

from ponder.profile_builder import PlayerProfile, GameProfile, MoveProfile
from ponder.dimensions.base import Dimension, DimensionResult
from ponder.layers import InsightGenerator, Insight


def dimension_result_to_dict(result: DimensionResult) -> dict:
    """Convert a DimensionResult to a serializable dict."""
    return {
        "value": result.value,
        "confidence": result.confidence,
        "details": result.details,
    }


def move_profile_to_dict(move: MoveProfile) -> dict:
    """Convert a MoveProfile to a serializable dict."""
    return {
        "move_number": move.move_number,
        "move_uci": move.move_uci,
        "fen": move.fen,
        "dimensions": {
            name: dimension_result_to_dict(result)
            for name, result in move.dimension_results.items()
        }
    }


def game_profile_to_dict(game: GameProfile) -> dict:
    """Convert a GameProfile to a serializable dict."""
    return {
        "game_id": game.game_id,
        "player": game.player,
        "color": game.color,
        "moves": [move_profile_to_dict(m) for m in game.moves],
    }


def insight_to_dict(insight: Insight) -> dict:
    """Convert an Insight to a serializable dict."""
    return {
        "category": insight.category,
        "importance": insight.importance,
        "title": insight.title,
        "description": insight.description,
        "evidence": insight.evidence,
        "dimensions": insight.dimensions,
    }


def player_profile_to_dict(profile: PlayerProfile, dimensions: list[Dimension]) -> dict:
    """Convert a PlayerProfile to a serializable dict."""
    summary = profile.summary(dimensions)
    
    # Generate insights
    generator = InsightGenerator()
    insights = generator.generate(summary)
    
    return {
        "player": profile.player,
        "exported_at": datetime.now().isoformat(),
        "summary": {
            "games_analyzed": summary["games_analyzed"],
            "total_moves": summary["total_moves"],
            "dimensions": {
                name: {
                    "mean": data["mean"],
                    "std": data["std"],
                    "n_samples": data["n_samples"],
                }
                for name, data in summary["dimensions"].items()
            }
        },
        "insights": [insight_to_dict(i) for i in insights],
        "games": [game_profile_to_dict(g) for g in profile.games],
    }


def export_profile(
    profile: PlayerProfile, 
    dimensions: list[Dimension],
    output_dir: str | Path,
) -> Path:
    """Export a player profile to JSON file."""
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    
    # Create unique filename with timestamp
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    safe_name = profile.player.replace(" ", "_").replace("/", "-")
    filename = f"{safe_name}_{timestamp}.json"
    
    output_path = output_dir / filename
    
    data = player_profile_to_dict(profile, dimensions)
    
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
    
    return output_path


def load_profile(path: str | Path) -> dict:
    """Load a profile from JSON file."""
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)
