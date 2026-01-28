"""Download sample PGN data from Lichess for testing."""

import urllib.request
from pathlib import Path


def download_player_games(username: str, max_games: int = 20, output_dir: Path = None):
    """Download games for a specific player from Lichess."""
    if output_dir is None:
        output_dir = Path(__file__).parent.parent / "data" / "sample_games"
    
    output_dir.mkdir(parents=True, exist_ok=True)
    output_file = output_dir / f"{username}.pgn"
    
    url = f"https://lichess.org/api/games/user/{username}?max={max_games}&rated=true&perfType=blitz,rapid&clocks=false&evals=false&opening=false"
    
    print(f"Downloading {max_games} games for {username}...")
    
    request = urllib.request.Request(
        url,
        headers={"Accept": "application/x-chess-pgn"}
    )
    
    with urllib.request.urlopen(request) as response:
        pgn_data = response.read().decode("utf-8")
    
    with open(output_file, "w", encoding="utf-8") as f:
        f.write(pgn_data)
    
    print(f"Saved to {output_file}")
    return output_file


def main():
    # Download games from a few different players with distinct styles
    players = [
        ("DrNykterstein", 20),      # Magnus Carlsen - universal style
        ("Bombegansen", 20),        # Another GM
        ("nihalsarin", 20),         # Nihal Sarin - tactical
    ]
    
    data_dir = Path(__file__).parent.parent / "data" / "sample_games"
    
    for username, count in players:
        try:
            download_player_games(username, count, data_dir)
        except Exception as e:
            print(f"Failed to download {username}: {e}")
    
    print(f"\nSample data saved to: {data_dir}")
    print("Run analysis with:")
    print(f"  ponder data/sample_games/DrNykterstein.pgn")
    print("Or:")
    print(f"  python -m ponder data/sample_games/DrNykterstein.pgn")


if __name__ == "__main__":
    main()
