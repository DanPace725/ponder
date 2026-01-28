"""
Command-line interface for Ponder.

Provides the main entry point for analyzing chess games and generating
cognitive profiles.
"""

import argparse
import sys
from pathlib import Path

from ponder.game_parser import load_games, load_single_game
from ponder.position_analyzer import PositionAnalyzer
from ponder.dimensions import (
    MobilityPreference,
    MaterialPreference,
    TensionPreference,
    RiskPreference,
    InitiativePreference,
    HopePreference,
    StructuralSoundness,
)
from ponder.profile_builder import ProfileBuilder, PlayerProfile, GameProfile
from ponder.exporter import export_profile
from ponder.layers import InsightGenerator
from ponder.report_generator import generate_report_from_file


def print_game_profile(profile, dimensions):
    """Print analysis results for a single game."""
    print(f"\n{'='*60}")
    print(f"Game: {profile.game_id}")
    print(f"Player: {profile.player} ({profile.color})")
    print(f"Moves analyzed: {len(profile.moves)}")
    print(f"{'='*60}")
    
    for dim in dimensions:
        mean = profile.dimension_mean(dim.name)
        std = profile.dimension_std(dim.name)
        n = len(profile.dimension_values(dim.name))
        
        if mean is not None:
            print(f"\n{dim.name}:")
            print(f"  Mean: {mean:+.2f}")
            if std is not None:
                print(f"  Std:  {std:.2f}")
            print(f"  Samples: {n}")
            print(f"  {interpret_dimension(dim.name, mean)}")
    
    # Build summary dict for insights
    summary = {
        "dimensions": {
            dim.name: {
                "mean": profile.dimension_mean(dim.name),
                "std": profile.dimension_std(dim.name),
            }
            for dim in dimensions
        }
    }
    print_insights(summary)


def interpret_dimension(dim_name: str, mean: float) -> str:
    """Generate interpretation text for a dimension value."""
    interpretations = {
        "Material Preference": {
            "high": "Materialistic - prioritizes piece retention",
            "low": "Willing to sacrifice material for compensation",
            "neutral": "Balanced material approach",
        },
        "Mobility Preference": {
            "high": "Prefers flexibility and keeping options open",
            "low": "Prefers committal, concrete moves",
            "neutral": "Balanced mobility approach",
        },
        "Tension Preference": {
            "high": "Maintains complexity and tension",
            "low": "Prefers simplification and resolution",
            "neutral": "Balanced tension handling",
        },
        "Risk Preference": {
            "high": "Risk-seeking - prefers volatile positions",
            "low": "Risk-averse - prefers stable positions",
            "neutral": "Balanced risk tolerance",
        },
        "Initiative Preference": {
            "high": "Aggressive - prefers forcing moves",
            "low": "Patient - prefers quiet improvements",
            "neutral": "Balanced initiative style",
        },
        "Hope/Deception Preference": {
            "high": "Tricky - sets practical problems for opponent",
            "low": "Objective - plays clean, engine-approved moves",
            "neutral": "Balanced practical play",
        },
        "Structural Soundness": {
            "high": "Positional - prioritizes pawn structure",
            "low": "Dynamic - accepts structural damage for activity",
            "neutral": "Balanced structural approach",
        },
    }
    
    thresholds = interpretations.get(dim_name, {
        "high": "Above average",
        "low": "Below average", 
        "neutral": "Neutral",
    })
    
    if mean > 0.3:
        return f"=> {thresholds['high']}"
    elif mean < -0.3:
        return f"=> {thresholds['low']}"
    else:
        return f"=> {thresholds['neutral']}"


def print_player_profile(profile, dimensions):
    """Print aggregated profile for a player."""
    summary = profile.summary(dimensions)
    
    print(f"\n{'='*60}")
    print(f"PLAYER PROFILE: {summary['player']}")
    print(f"Games analyzed: {summary['games_analyzed']}")
    print(f"Total moves: {summary['total_moves']}")
    print(f"{'='*60}")
    
    for dim in dimensions:
        dim_data = summary['dimensions'][dim.name]
        if dim_data['mean'] is not None:
            print(f"\n{dim.name}:")
            print(f"  Mean: {dim_data['mean']:+.2f}")
            if dim_data['std'] is not None:
                print(f"  Std:  {dim_data['std']:.2f}")
            print(f"  Samples: {dim_data['n_samples']}")
            print(f"  {interpret_dimension(dim.name, dim_data['mean'])}")
    
    # Generate and print insights
    print_insights(summary)


def print_insights(summary: dict):
    """Print L5 interpretation insights."""
    generator = InsightGenerator()
    insights = generator.generate(summary)
    
    if not insights:
        return
    
    # Group by category
    archetypes = [i for i in insights if i.category == "archetype"]
    cross = [i for i in insights if i.category == "cross_dimension"]
    suggestions = [i for i in insights if i.category == "suggestion"]
    
    if archetypes:
        print(f"\n{'='*60}")
        print("COGNITIVE PROFILE INTERPRETATION")
        print(f"{'='*60}")
        for insight in archetypes:
            print(f"\n{insight.title}")
            print(f"  {insight.description}")
    
    if cross:
        print(f"\n{'-'*40}")
        print("Pattern Insights:")
        for insight in cross[:3]:
            print(f"\n* {insight.title}")
            print(f"  {insight.description}")
    
    if suggestions:
        print(f"\n{'-'*40}")
        print("Suggestions for Improvement:")
        for insight in suggestions[:2]:
            print(f"\n* {insight.title}")
            print(f"  {insight.description}")


def main():
    """Main entry point for the Ponder CLI."""
    parser = argparse.ArgumentParser(
        prog="ponder",
        description="Ponder: Extract cognitive profiles from chess games",
        epilog="Learn more at https://github.com/yourusername/ponder",
    )
    parser.add_argument("pgn_file", help="Path to PGN file")
    parser.add_argument(
        "--player", "-p",
        help="Player name to analyze (analyzes White if not specified)"
    )
    parser.add_argument(
        "--depth", "-d",
        type=int,
        default=16,
        help="Stockfish analysis depth (default: 16)"
    )
    parser.add_argument(
        "--moves", "-m",
        type=int,
        default=5,
        help="Number of alternative moves to consider (default: 5)"
    )
    parser.add_argument(
        "--stockfish",
        help="Path to Stockfish executable"
    )
    parser.add_argument(
        "--single", "-s",
        action="store_true",
        help="Analyze only the first game"
    )
    parser.add_argument(
        "--games", "-g",
        type=int,
        help="Maximum number of games to analyze"
    )
    parser.add_argument(
        "--output", "-o",
        default="output/profiles",
        help="Output directory for profile JSON files (default: output/profiles)"
    )
    parser.add_argument(
        "--html",
        action="store_true",
        help="Also generate HTML report"
    )
    parser.add_argument(
        "--version", "-v",
        action="version",
        version="%(prog)s 0.1.0"
    )
    
    args = parser.parse_args()
    
    pgn_path = Path(args.pgn_file)
    if not pgn_path.exists():
        print(f"Error: File not found: {pgn_path}")
        sys.exit(1)
    
    print(f"Initializing Stockfish (depth={args.depth})...")
    try:
        analyzer = PositionAnalyzer(
            stockfish_path=args.stockfish,
            depth=args.depth,
            num_moves=args.moves,
        )
    except RuntimeError as e:
        print(f"Error: {e}")
        sys.exit(1)
    
    # Set up dimensions (all 7 cognitive dimensions)
    dimensions = [
        MaterialPreference(analyzer),
        MobilityPreference(analyzer),
        TensionPreference(analyzer),
        RiskPreference(analyzer),
        InitiativePreference(analyzer),
        HopePreference(analyzer),
        StructuralSoundness(analyzer),
    ]
    
    def progress(msg: str):
        print(msg, flush=True)
    
    builder = ProfileBuilder(analyzer, dimensions, progress_callback=progress)
    
    print(f"Loading games from {pgn_path}...")
    
    if args.single:
        # Analyze single game
        game = load_single_game(pgn_path)
        if game is None:
            print("Error: No games found in file")
            sys.exit(1)
        
        print(f"Analyzing: {game.metadata.white} vs {game.metadata.black}")
        game_profile = builder.analyze_game(game, args.player)
        print_game_profile(game_profile, dimensions)
        
        # Wrap in PlayerProfile for export
        player_profile = PlayerProfile(player=game_profile.player)
        player_profile.add_game(game_profile)
        
        # Export to JSON
        output_path = export_profile(player_profile, dimensions, args.output)
        print(f"\nProfile exported to: {output_path}")
        
        # Generate HTML if requested
        if args.html:
            html_path = generate_report_from_file(output_path)
            print(f"HTML report: {html_path}")
    else:
        # Analyze all games for a player
        if not args.player:
            # Get player from first game
            first_game = load_single_game(pgn_path)
            if first_game is None:
                print("Error: No games found in file")
                sys.exit(1)
            args.player = first_game.metadata.white
            print(f"No player specified, analyzing: {args.player}")
        
        games = list(load_games(pgn_path))
        total_games = len(games)
        
        if args.games and args.games < total_games:
            games = games[:args.games]
            print(f"Found {total_games} games, analyzing first {len(games)}")
        else:
            print(f"Found {len(games)} games")
        
        profile = builder.analyze_games(games, args.player)
        print_player_profile(profile, dimensions)
        
        # Export to JSON
        output_path = export_profile(profile, dimensions, args.output)
        print(f"\nProfile exported to: {output_path}")
        
        # Generate HTML if requested
        if args.html:
            html_path = generate_report_from_file(output_path)
            print(f"HTML report: {html_path}")
    
    analyzer.close()
    print("\nDone!")


if __name__ == "__main__":
    main()
