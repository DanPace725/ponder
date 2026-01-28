# Ponder

**Cognitive profiling through chess decision analysis**

*What does the way you play chess reveal about how you think?*

---

Ponder extracts cognitive profiles from chess games by analyzing decision-making patterns rather than move quality. Traditional chess analysis asks "was this move good or bad?" — Ponder asks "what does this choice reveal about the decision-maker's cognitive preferences?"

> **The key insight:** We treat deviation from engine recommendations as *signal* (preference), not *noise* (error).

## Features

- **7 Cognitive Dimensions** — Material, Mobility, Tension, Risk, Initiative, Hope/Deception, Structural Soundness
- **Profile Aggregation** — Builds stable cognitive fingerprints across multiple games
- **Natural Language Insights** — Generates human-readable interpretations and suggestions
- **HTML Reports** — Interactive visualizations of your cognitive profile
- **Local & Private** — Runs entirely on your machine, no data uploaded

## The Seven Dimensions

Each dimension measures decision preferences as differentials between chosen moves and alternatives:

| Dimension | What It Measures |
|-----------|------------------|
| **Material** | Willingness to sacrifice pieces for compensation |
| **Mobility** | Preference for flexibility vs committal moves |
| **Tension** | Tendency to maintain complexity vs simplify |
| **Risk** | Attraction to volatile vs stable positions |
| **Initiative** | Preference for forcing moves vs quiet improvements |
| **Hope/Deception** | Setting practical problems that bet on opponent error |
| **Structure** | Acceptance of positional weaknesses for activity |

## Quick Start

### Prerequisites

- Python 3.9+
- Stockfish chess engine

### Installation

```bash
# Clone the repository
git clone https://github.com/yourusername/ponder.git
cd ponder

# Install in development mode
pip install -e .

# Or install dependencies manually
pip install -r requirements.txt

# Set up Stockfish (downloads automatically)
python scripts/setup_stockfish.py
```

### Usage

After installation, you can use Ponder via the command line:

```bash
# Using the installed command
ponder games.pgn --player "YourUsername" --html

# Or using Python module syntax
python -m ponder games.pgn --player "YourUsername" --html

# Analyze with custom depth
ponder games.pgn -p "YourUsername" -d 20 --html

# Analyze a single game
ponder games.pgn --single
```

### Getting Your Games

Download your games from [Lichess](https://lichess.org) or [Chess.com](https://chess.com) as PGN files, or use the included script:

```bash
python scripts/download_sample_data.py
```

## Output

Ponder generates:

- **JSON Profile** — Raw dimensional data for further analysis
- **HTML Report** — Interactive visualization with charts and insights

Reports are saved to `output/profiles/` by default.

## Example Output

```
PLAYER PROFILE: DrNykterstein
Games analyzed: 50
Total moves: 1,847

Material Preference:
  Mean: -0.42
  => Willing to sacrifice material for compensation

Risk Preference:
  Mean: +0.67
  => Risk-seeking - prefers volatile positions

COGNITIVE PROFILE INTERPRETATION

The Aggressive Calculator
  High risk tolerance combined with material flexibility suggests
  a player who thrives in tactical complications and sharp positions.
```

## Project Structure

```
ponder/
├── ponder/                 # Main package
│   ├── __init__.py         # Package exports
│   ├── __main__.py         # Entry point for python -m ponder
│   ├── cli.py              # Command-line interface
│   ├── game_parser.py      # PGN parsing
│   ├── position_analyzer.py # Stockfish integration
│   ├── profile_builder.py  # Profile aggregation
│   ├── exporter.py         # JSON export
│   ├── report_generator.py # HTML reports
│   ├── dimensions/         # Cognitive dimension calculators
│   │   ├── base.py
│   │   ├── material.py
│   │   ├── mobility.py
│   │   ├── tension.py
│   │   ├── risk.py
│   │   ├── initiative.py
│   │   ├── hope.py
│   │   └── structure.py
│   └── layers/             # Analysis layers
│       ├── mechanical.py   # L1: Board computations
│       └── interpretation.py # L5: Natural language
├── scripts/                # Utility scripts
├── data/                   # Sample games
├── output/                 # Generated profiles
├── pyproject.toml          # Package configuration
└── README.md
```

## Architecture

Ponder uses a layered measurement architecture:

```
Layer 0: Ground State      — Raw board configuration
Layer 1: Mechanical        — Material, mobility, piece interactions
Layer 2: Evaluative        — Stockfish position analysis
Layer 3: Differentials     — Chosen move vs alternatives (cognitive signal)
Layer 4: Aggregate         — Stable patterns across games
Layer 5: Interpretation    — Natural language insights
```

## Programmatic Usage

```python
import ponder

# Load games
games = list(ponder.load_games("games.pgn"))

# Set up analyzer
analyzer = ponder.PositionAnalyzer(depth=16)

# Create dimension calculators
dimensions = [
    ponder.MaterialPreference(analyzer),
    ponder.MobilityPreference(analyzer),
    ponder.TensionPreference(analyzer),
    ponder.RiskPreference(analyzer),
    ponder.InitiativePreference(analyzer),
    ponder.HopePreference(analyzer),
    ponder.StructuralSoundness(analyzer),
]

# Build profile
builder = ponder.ProfileBuilder(analyzer, dimensions)
profile = builder.analyze_games(games, player="username")

# Export
ponder.export_profile(profile, dimensions, "output/")
```

## Theoretical Foundation

This project builds on the insight that chess provides a perfect substrate for cognitive profiling:

- **Closed rules** — No ambiguity about legal moves
- **Full observability** — Complete game state known
- **Discrete decisions** — Clear choice points
- **Rich counterfactuals** — What they could have done but didn't

Very few human activities are this analyzable without invasive measurement. Chess games are already being played by millions daily, generating a perfect dataset for studying decision-making patterns.

## CLI Options

| Option | Description |
|--------|-------------|
| `pgn_file` | Path to PGN file (required) |
| `-p, --player` | Player name to analyze |
| `-d, --depth` | Stockfish analysis depth (default: 16) |
| `-m, --moves` | Alternative moves to consider (default: 5) |
| `-g, --games` | Maximum games to analyze |
| `-s, --single` | Analyze only first game |
| `-o, --output` | Output directory |
| `--html` | Generate HTML report |
| `--stockfish` | Custom Stockfish path |
| `-v, --version` | Show version |

## Development

```bash
# Install with dev dependencies
pip install -e ".[dev]"

# Run tests
pytest

# Format code
black ponder/
ruff check ponder/
```

## Future Work

- [ ] Lichess/Chess.com API integration
- [ ] Player comparison tool
- [ ] Temporal tracking (profile evolution over time)
- [ ] Opening-specific profiles
- [ ] Web application interface

## License

MIT License — See [LICENSE](LICENSE) for details.

## Acknowledgments

- [python-chess](https://python-chess.readthedocs.io/) — Chess library
- [Stockfish](https://stockfishchess.org/) — Chess engine
- The chess community for making games publicly available

---

<p align="center">
  <em>Ponder: Because every move tells a story about how you think.</em>
</p>
