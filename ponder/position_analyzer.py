"""
Chess position analysis using Stockfish engine.

Provides evaluation of positions and moves using the Stockfish chess engine,
including multi-PV analysis for comparing alternative moves.
"""

import chess
from stockfish import Stockfish
from dataclasses import dataclass
from pathlib import Path
import platform
import shutil


@dataclass
class MoveAnalysis:
    """Analysis data for a single move."""
    move: chess.Move
    score_cp: int | None  # centipawns, None if mate
    mate_in: int | None   # moves to mate, None if not mate
    is_capture: bool
    is_check: bool
    
    @property
    def is_mate_score(self) -> bool:
        return self.mate_in is not None
    
    def score_for_comparison(self, favor_mate: bool = True) -> float:
        """Return a comparable score value. Mate scores are converted to large values."""
        if self.mate_in is not None:
            if self.mate_in > 0:
                return 100000 - self.mate_in * 100 if favor_mate else 100000
            else:
                return -100000 - self.mate_in * 100 if favor_mate else -100000
        return float(self.score_cp or 0)


@dataclass 
class PositionAnalysis:
    """Complete analysis of a chess position."""
    fen: str
    best_moves: list[MoveAnalysis]  # ordered by strength
    chosen_move: MoveAnalysis | None
    legal_move_count: int
    
    @property
    def is_forced(self) -> bool:
        """Position has only one legal move."""
        return self.legal_move_count == 1
    
    @property
    def alternatives(self) -> list[MoveAnalysis]:
        """Top moves excluding the chosen move."""
        if self.chosen_move is None:
            return self.best_moves
        return [m for m in self.best_moves if m.move != self.chosen_move.move]


def find_stockfish() -> str | None:
    """Try to find Stockfish executable."""
    # Check PATH first
    path_stockfish = shutil.which("stockfish")
    if path_stockfish:
        return path_stockfish
    
    # Check local project stockfish folder (created by setup script)
    local_stockfish_dir = Path(__file__).parent.parent / "stockfish"
    if local_stockfish_dir.exists():
        # Search recursively for any stockfish executable
        for path in local_stockfish_dir.rglob("stockfish*.exe"):
            if path.is_file():
                return str(path)
        for path in local_stockfish_dir.rglob("stockfish"):
            if path.is_file() and not path.suffix:
                return str(path)
    
    # Check common locations
    candidates = []
    if platform.system() == "Windows":
        candidates.extend([
            r"C:\Program Files\Stockfish\stockfish.exe",
            r"C:\Program Files (x86)\Stockfish\stockfish.exe",
            str(Path.home() / "stockfish" / "stockfish.exe"),
        ])
    else:
        candidates.extend([
            "/usr/local/bin/stockfish",
            "/usr/bin/stockfish",
            "/opt/homebrew/bin/stockfish",
            str(Path.home() / "stockfish" / "stockfish"),
        ])
    
    for candidate in candidates:
        if Path(candidate).exists():
            return candidate
    
    return None


class PositionAnalyzer:
    """Analyzes chess positions using Stockfish engine."""
    
    def __init__(self, stockfish_path: str | None = None, depth: int = 16, num_moves: int = 5):
        self.depth = depth
        self.num_moves = num_moves
        
        if stockfish_path is None:
            stockfish_path = find_stockfish()
        
        if stockfish_path is None:
            raise RuntimeError(
                "Stockfish not found. Please install Stockfish:\n"
                "  Windows: Download from https://stockfishchess.org/download/\n"
                "  macOS: brew install stockfish\n"
                "  Linux: sudo apt install stockfish"
            )
        
        self.engine = Stockfish(
            path=stockfish_path,
            depth=depth,
            parameters={
                "Threads": 2,
                "Hash": 128,
                "MultiPV": num_moves,
            }
        )
    
    def analyze_position(self, board: chess.Board, chosen_move: chess.Move | None = None) -> PositionAnalysis:
        """Analyze a position and return top moves with evaluations."""
        fen = board.fen()
        self.engine.set_fen_position(fen)
        
        legal_moves = list(board.legal_moves)
        
        # Get top N moves from engine
        top_moves = self.engine.get_top_moves(self.num_moves)
        
        best_moves = []
        for move_info in top_moves:
            uci = move_info["Move"]
            move = chess.Move.from_uci(uci)
            
            # Extract score
            if "Mate" in move_info:
                score_cp = None
                mate_in = move_info["Mate"]
            else:
                score_cp = move_info.get("Centipawn", 0)
                mate_in = None
            
            analysis = MoveAnalysis(
                move=move,
                score_cp=score_cp,
                mate_in=mate_in,
                is_capture=board.is_capture(move),
                is_check=board.gives_check(move),
            )
            best_moves.append(analysis)
        
        # Find chosen move analysis
        chosen_analysis = None
        if chosen_move:
            # Check if chosen move is in top moves
            for ma in best_moves:
                if ma.move == chosen_move:
                    chosen_analysis = ma
                    break
            
            # If not in top moves, analyze it separately
            if chosen_analysis is None:
                self.engine.set_fen_position(fen)
                eval_result = self.engine.get_evaluation()
                
                # Make the move and get evaluation from opponent's perspective
                board_copy = board.copy()
                board_copy.push(chosen_move)
                self.engine.set_fen_position(board_copy.fen())
                after_eval = self.engine.get_evaluation()
                
                # Convert to moving side's perspective
                if after_eval["type"] == "mate":
                    score_cp = None
                    mate_in = -after_eval["value"]  # flip for side that moved
                else:
                    score_cp = -after_eval["value"]  # flip for side that moved
                    mate_in = None
                
                chosen_analysis = MoveAnalysis(
                    move=chosen_move,
                    score_cp=score_cp,
                    mate_in=mate_in,
                    is_capture=board.is_capture(chosen_move),
                    is_check=board.gives_check(chosen_move),
                )
        
        return PositionAnalysis(
            fen=fen,
            best_moves=best_moves,
            chosen_move=chosen_analysis,
            legal_move_count=len(legal_moves),
        )
    
    def get_mobility_count(self, board: chess.Board) -> int:
        """Count total legal moves (simple mobility metric)."""
        return len(list(board.legal_moves))
    
    def get_piece_mobility(self, board: chess.Board, color: chess.Color) -> dict[chess.PieceType, int]:
        """Count squares each piece type can reach."""
        mobility = {pt: 0 for pt in chess.PIECE_TYPES}
        
        for move in board.legal_moves:
            piece = board.piece_at(move.from_square)
            if piece and piece.color == color:
                mobility[piece.piece_type] += 1
        
        return mobility
    
    def close(self):
        """Clean up engine resources."""
        if hasattr(self, 'engine'):
            del self.engine
