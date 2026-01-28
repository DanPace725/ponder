"""Helper script to download and set up Stockfish."""

import platform
import urllib.request
import zipfile
import tarfile
import os
import stat
from pathlib import Path
import shutil


STOCKFISH_URL_BASE = "https://github.com/official-stockfish/Stockfish/releases/latest/download/"


def get_stockfish_url():
    """Get the appropriate Stockfish download URL for this platform."""
    system = platform.system()
    machine = platform.machine().lower()
    
    if system == "Windows":
        return STOCKFISH_URL_BASE + "stockfish-windows-x86-64-avx2.zip"
    elif system == "Darwin":  # macOS
        if "arm" in machine:
            return STOCKFISH_URL_BASE + "stockfish-macos-m1-apple-silicon.tar"
        else:
            return STOCKFISH_URL_BASE + "stockfish-macos-x86-64-avx2.tar"
    elif system == "Linux":
        return STOCKFISH_URL_BASE + "stockfish-ubuntu-x86-64-avx2.tar"
    else:
        raise RuntimeError(f"Unsupported platform: {system}")


def download_and_extract_stockfish(install_dir: Path = None):
    """Download and extract Stockfish to the specified directory."""
    if install_dir is None:
        install_dir = Path(__file__).parent.parent / "stockfish"
    
    install_dir.mkdir(parents=True, exist_ok=True)
    
    url = get_stockfish_url()
    filename = url.split("/")[-1]
    download_path = install_dir / filename
    
    print(f"Downloading Stockfish from {url}...")
    urllib.request.urlretrieve(url, download_path)
    
    print(f"Extracting to {install_dir}...")
    
    if filename.endswith(".zip"):
        with zipfile.ZipFile(download_path, "r") as zf:
            zf.extractall(install_dir)
    elif filename.endswith(".tar"):
        with tarfile.open(download_path, "r") as tf:
            tf.extractall(install_dir)
    
    # Find the executable
    system = platform.system()
    
    exe_path = None
    for root, dirs, files in os.walk(install_dir):
        for f in files:
            # Look for stockfish executable (not .zip, .tar, etc.)
            if f.startswith("stockfish") and f.endswith(".exe"):
                exe_path = Path(root) / f
                break
            elif f == "stockfish" and system != "Windows":
                exe_path = Path(root) / f
                break
        if exe_path:
            break
    
    if exe_path is None:
        raise RuntimeError("Could not find Stockfish executable after extraction")
    
    # Make executable on Unix
    if system != "Windows":
        exe_path.chmod(exe_path.stat().st_mode | stat.S_IEXEC)
    
    print(f"Stockfish installed at: {exe_path}")
    
    # Clean up download
    download_path.unlink()
    return exe_path


def check_stockfish():
    """Check if Stockfish is already installed."""
    stockfish_path = shutil.which("stockfish")
    if stockfish_path:
        print(f"Stockfish found in PATH: {stockfish_path}")
        return stockfish_path
    
    # Check local installation
    local_dir = Path(__file__).parent.parent / "stockfish"
    if local_dir.exists():
        for root, dirs, files in os.walk(local_dir):
            for f in files:
                if "stockfish" in f.lower():
                    exe_path = Path(root) / f
                    print(f"Local Stockfish found: {exe_path}")
                    return exe_path
    
    return None


def main():
    existing = check_stockfish()
    if existing:
        print("Stockfish is already installed!")
        return
    
    print("Stockfish not found. Installing...")
    try:
        exe_path = download_and_extract_stockfish()
        print(f"\nStockfish installed successfully!")
        print(f"Path: {exe_path}")
        print(f"\nYou can now run Ponder with:")
        print(f"  ponder --stockfish \"{exe_path}\" your_games.pgn")
        print("Or:")
        print(f"  python -m ponder --stockfish \"{exe_path}\" your_games.pgn")
    except Exception as e:
        print(f"Error installing Stockfish: {e}")
        print("\nManual installation:")
        print("  1. Download from https://stockfishchess.org/download/")
        print("  2. Extract and note the path to stockfish.exe")
        print("  3. Run: ponder --stockfish <path> your_games.pgn")


if __name__ == "__main__":
    main()
