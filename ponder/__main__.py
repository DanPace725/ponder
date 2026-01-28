"""
Entry point for running Ponder as a module.

Usage:
    python -m ponder games.pgn --player "Username" --html
"""

from ponder.cli import main

if __name__ == "__main__":
    main()
