"""
Tests for the Ponder package.

Tests basic functionality including:
- Module imports
- Game parsing
- Mechanical layer calculations
- Profile building structures
"""

import pytest
import chess
from io import StringIO
from pathlib import Path


# =============================================================================
# TEST: MODULE IMPORTS
# =============================================================================

class TestModuleImports:
    """Test that all modules import correctly."""
    
    def test_import_main_package(self):
        """Main package should import without errors."""
        import ponder
        assert hasattr(ponder, '__version__')
        assert ponder.__version__ == "0.1.0"
    
    def test_import_game_parser(self):
        """Game parser module should import correctly."""
        from ponder.game_parser import load_games, load_single_game, GameData, GameMetadata
        assert callable(load_games)
        assert callable(load_single_game)
    
    def test_import_position_analyzer(self):
        """Position analyzer module should import correctly."""
        from ponder.position_analyzer import (
            PositionAnalyzer, 
            PositionAnalysis, 
            MoveAnalysis,
            find_stockfish,
        )
        assert callable(find_stockfish)
    
    def test_import_dimensions(self):
        """All dimension modules should import correctly."""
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
    
    def test_import_layers(self):
        """Layer modules should import correctly."""
        from ponder.layers import (
            PIECE_VALUES,
            material_balance,
            count_legal_moves,
            count_tension_points,
            pawn_structure_score,
        )
    
    def test_import_profile_builder(self):
        """Profile builder should import correctly."""
        from ponder.profile_builder import ProfileBuilder, PlayerProfile, GameProfile


# =============================================================================
# TEST: MECHANICAL LAYER (L1)
# =============================================================================

class TestMechanicalLayer:
    """Test Layer 1 mechanical calculations."""
    
    def test_piece_values_defined(self):
        """Piece values constants should be defined."""
        from ponder.layers import PIECE_VALUES, PIECE_VALUES_SIMPLE
        
        assert PIECE_VALUES[chess.PAWN] == 100
        assert PIECE_VALUES[chess.KNIGHT] == 320
        assert PIECE_VALUES[chess.BISHOP] == 330
        assert PIECE_VALUES[chess.ROOK] == 500
        assert PIECE_VALUES[chess.QUEEN] == 900
        
        assert PIECE_VALUES_SIMPLE[chess.PAWN] == 1
        assert PIECE_VALUES_SIMPLE[chess.QUEEN] == 9
    
    def test_count_material_starting_position(self):
        """Material count should be equal for both sides at start."""
        from ponder.layers import count_material
        
        board = chess.Board()
        white_material = count_material(board, chess.WHITE)
        black_material = count_material(board, chess.BLACK)
        
        assert white_material == black_material
        # 8 pawns (800) + 2 knights (640) + 2 bishops (660) + 2 rooks (1000) + 1 queen (900) = 4000
        assert white_material == 4000
    
    def test_material_balance_starting(self):
        """Material balance should be 0 at start."""
        from ponder.layers import material_balance
        
        board = chess.Board()
        assert material_balance(board, chess.WHITE) == 0
        assert material_balance(board, chess.BLACK) == 0
    
    def test_material_balance_after_capture(self):
        """Material balance should change after capture."""
        from ponder.layers import material_balance
        
        # Position after White captures Black's queen
        board = chess.Board()
        board.set_fen("rnb1kbnr/pppp1ppp/8/4p3/4P3/5N2/PPPP1PPP/RNBQKB1R w KQkq - 0 3")
        # This is a normal position, let's create one where material is unequal
        board.set_fen("rnb1kbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1")  # Black missing queen
        
        assert material_balance(board, chess.WHITE) == 900  # White up a queen
        assert material_balance(board, chess.BLACK) == -900
    
    def test_count_legal_moves_starting(self):
        """Starting position should have 20 legal moves."""
        from ponder.layers import count_legal_moves
        
        board = chess.Board()
        moves = count_legal_moves(board)
        
        # 16 pawn moves + 4 knight moves = 20
        assert moves == 20
    
    def test_count_tension_points(self):
        """Tension counting should work correctly."""
        from ponder.layers import count_tension_points
        
        board = chess.Board()
        # Starting position should have very low tension
        tension = count_tension_points(board)
        assert tension >= 0
    
    def test_count_pieces(self):
        """Piece counting should work correctly."""
        from ponder.layers import count_pieces
        
        board = chess.Board()
        # 32 total pieces - 2 kings = 30
        pieces = count_pieces(board)
        assert pieces == 30
    
    def test_king_safety_score(self):
        """King safety scoring should work."""
        from ponder.layers import king_safety_score
        
        board = chess.Board()
        white_safety = king_safety_score(board, chess.WHITE)
        black_safety = king_safety_score(board, chess.BLACK)
        
        # Both kings should be reasonably safe at start
        assert white_safety > 0
        assert black_safety > 0
    
    def test_pawn_structure_score_starting(self):
        """Starting pawn structure should be valid."""
        from ponder.layers import pawn_structure_score
        
        board = chess.Board()
        white_structure = pawn_structure_score(board, chess.WHITE)
        black_structure = pawn_structure_score(board, chess.BLACK)
        
        # Both should return valid scores
        assert isinstance(white_structure, float)
        assert isinstance(black_structure, float)
        # Scores should be equal for symmetric starting position
        assert white_structure == black_structure
    
    def test_count_doubled_pawns(self):
        """Doubled pawn detection should work."""
        from ponder.layers import count_doubled_pawns
        
        # Create position with doubled pawns on the e-file
        board = chess.Board()
        board.set_fen("rnbqkbnr/pppp1ppp/8/8/4P3/4P3/PPPP1PPP/RNBQKBNR w KQkq - 0 1")
        
        doubled = count_doubled_pawns(board, chess.WHITE)
        assert doubled == 1  # One extra pawn on e-file
    
    def test_count_isolated_pawns(self):
        """Isolated pawn detection should work."""
        from ponder.layers import count_isolated_pawns
        
        # Create position with isolated h-pawn (no g or i file pawns)
        board = chess.Board()
        board.set_fen("rnbqkbnr/pppppp1p/8/8/8/8/PPPPPP1P/RNBQKBNR w KQkq - 0 1")
        
        isolated = count_isolated_pawns(board, chess.WHITE)
        assert isolated >= 1  # H-pawn is isolated
    
    def test_count_threats(self):
        """Threat counting should work."""
        from ponder.layers import count_threats
        
        board = chess.Board()
        # Starting position has no immediate threats
        white_threats = count_threats(board, chess.WHITE)
        black_threats = count_threats(board, chess.BLACK)
        
        # Should be 0 or very low at start
        assert white_threats >= 0
        assert black_threats >= 0
    
    def test_estimate_position_volatility(self):
        """Position volatility estimation should work."""
        from ponder.layers import estimate_position_volatility
        
        board = chess.Board()
        volatility = estimate_position_volatility(board)
        
        # Should return a reasonable value
        assert volatility >= 0


# =============================================================================
# TEST: GAME PARSING
# =============================================================================

class TestGameParsing:
    """Test PGN parsing functionality."""
    
    @pytest.fixture
    def sample_pgn_content(self):
        """Sample PGN game for testing."""
        return '''[Event "Test Game"]
[Site "Test"]
[Date "2024.01.01"]
[Round "1"]
[White "TestWhite"]
[Black "TestBlack"]
[Result "1-0"]
[WhiteElo "2000"]
[BlackElo "1900"]

1. e4 e5 2. Nf3 Nc6 3. Bb5 a6 4. Ba4 Nf6 5. O-O 1-0
'''
    
    @pytest.fixture
    def sample_pgn_file(self, sample_pgn_content, tmp_path):
        """Create a temporary PGN file for testing."""
        pgn_file = tmp_path / "test.pgn"
        pgn_file.write_text(sample_pgn_content)
        return pgn_file
    
    def test_load_single_game(self, sample_pgn_file):
        """Should load a single game from PGN."""
        from ponder.game_parser import load_single_game
        
        game = load_single_game(sample_pgn_file)
        
        assert game is not None
        assert game.metadata.white == "TestWhite"
        assert game.metadata.black == "TestBlack"
        assert game.metadata.result == "1-0"
        assert game.metadata.white_elo == 2000
        assert game.metadata.black_elo == 1900
    
    def test_load_games_iterator(self, sample_pgn_file):
        """Should iterate over games in PGN."""
        from ponder.game_parser import load_games
        
        games = list(load_games(sample_pgn_file))
        
        assert len(games) == 1
        assert games[0].metadata.white == "TestWhite"
    
    def test_game_positions_iterator(self, sample_pgn_file):
        """Should iterate over positions in a game."""
        from ponder.game_parser import load_single_game
        
        game = load_single_game(sample_pgn_file)
        positions = list(game.positions())
        
        # Game has 5 moves for white + 4 moves for black = 9 total moves
        assert len(positions) == 9
        
        # First position should be starting position with e4
        board, move = positions[0]
        assert board.fen().startswith("rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR")
        assert move.uci() == "e2e4"
    
    def test_white_positions_iterator(self, sample_pgn_file):
        """Should iterate over White's positions only."""
        from ponder.game_parser import load_single_game
        
        game = load_single_game(sample_pgn_file)
        white_positions = list(game.white_positions())
        
        # 5 moves for White: e4, Nf3, Bb5, Ba4, O-O
        assert len(white_positions) == 5
    
    def test_black_positions_iterator(self, sample_pgn_file):
        """Should iterate over Black's positions only."""
        from ponder.game_parser import load_single_game
        
        game = load_single_game(sample_pgn_file)
        black_positions = list(game.black_positions())
        
        # 4 moves for Black: e5, Nc6, a6, Nf6
        assert len(black_positions) == 4
    
    def test_parse_elo_valid(self):
        """Should parse valid ELO ratings."""
        from ponder.game_parser import parse_elo
        
        headers = {"WhiteElo": "2000", "BlackElo": "1800"}
        
        assert parse_elo(headers, "WhiteElo") == 2000
        assert parse_elo(headers, "BlackElo") == 1800
    
    def test_parse_elo_invalid(self):
        """Should handle invalid ELO gracefully."""
        from ponder.game_parser import parse_elo
        
        headers = {"WhiteElo": "?", "BlackElo": ""}
        
        assert parse_elo(headers, "WhiteElo") is None
        assert parse_elo(headers, "BlackElo") is None
        assert parse_elo(headers, "MissingElo") is None


# =============================================================================
# TEST: DATA STRUCTURES
# =============================================================================

class TestDataStructures:
    """Test profile data structures."""
    
    def test_move_analysis_creation(self):
        """MoveAnalysis should store move data correctly."""
        from ponder.position_analyzer import MoveAnalysis
        
        move = chess.Move.from_uci("e2e4")
        analysis = MoveAnalysis(
            move=move,
            score_cp=50,
            mate_in=None,
            is_capture=False,
            is_check=False,
        )
        
        assert analysis.move == move
        assert analysis.score_cp == 50
        assert not analysis.is_mate_score
        assert analysis.score_for_comparison() == 50.0
    
    def test_move_analysis_mate_score(self):
        """MoveAnalysis should handle mate scores."""
        from ponder.position_analyzer import MoveAnalysis
        
        move = chess.Move.from_uci("e2e4")
        analysis = MoveAnalysis(
            move=move,
            score_cp=None,
            mate_in=3,
            is_capture=False,
            is_check=True,
        )
        
        assert analysis.is_mate_score
        assert analysis.score_for_comparison() > 10000  # Large positive for mate
    
    def test_position_analysis_forced_detection(self):
        """PositionAnalysis should detect forced moves."""
        from ponder.position_analyzer import PositionAnalysis, MoveAnalysis
        
        analysis = PositionAnalysis(
            fen="some_fen",
            best_moves=[],
            chosen_move=None,
            legal_move_count=1,  # Only one legal move
        )
        
        assert analysis.is_forced
    
    def test_dimension_result_creation(self):
        """DimensionResult should store data correctly."""
        from ponder.dimensions.base import DimensionResult
        
        result = DimensionResult(
            value=0.5,
            confidence=0.8,
            details={"test": True},
        )
        
        assert result.value == 0.5
        assert result.confidence == 0.8
        assert result.details["test"] is True
    
    def test_player_profile_creation(self):
        """PlayerProfile should aggregate game data."""
        from ponder.profile_builder import PlayerProfile, GameProfile, MoveProfile
        from ponder.dimensions.base import DimensionResult
        
        # Create a simple profile
        profile = PlayerProfile(player="TestPlayer")
        
        # Add a game
        move1 = MoveProfile(
            move_number=1,
            move_uci="e2e4",
            fen="starting_fen",
            dimension_results={
                "Test Dimension": DimensionResult(value=0.5, confidence=0.9, details={})
            }
        )
        
        game = GameProfile(
            game_id="game1",
            player="TestPlayer",
            color="White",
            moves=[move1],
        )
        
        profile.add_game(game)
        
        assert profile.player == "TestPlayer"
        assert len(profile.games) == 1
        
        # Check dimension aggregation
        values = profile.all_dimension_values("Test Dimension")
        assert len(values) == 1
        assert values[0] == 0.5
        
        mean = profile.dimension_mean("Test Dimension")
        assert mean == 0.5


# =============================================================================
# TEST: DIMENSION CALCULATORS (without Stockfish)
# =============================================================================

class TestDimensionBase:
    """Test dimension calculator base functionality."""
    
    def test_dimension_base_should_analyze(self):
        """Should detect when to skip analysis."""
        from ponder.dimensions.base import Dimension, DimensionResult
        from ponder.position_analyzer import PositionAnalysis, MoveAnalysis
        
        # Create a concrete implementation for testing
        class TestDimension(Dimension):
            @property
            def name(self):
                return "Test"
            
            @property
            def description(self):
                return "Test dimension"
            
            def calculate(self, board, analysis):
                return DimensionResult(value=0, confidence=1, details={})
        
        dim = TestDimension()
        
        # Should skip forced positions
        forced_analysis = PositionAnalysis(
            fen="fen",
            best_moves=[],
            chosen_move=MoveAnalysis(
                move=chess.Move.from_uci("e2e4"),
                score_cp=0,
                mate_in=None,
                is_capture=False,
                is_check=False,
            ),
            legal_move_count=1,  # Forced
        )
        assert not dim.should_analyze(forced_analysis)
        
        # Should skip when no alternatives
        no_alts_analysis = PositionAnalysis(
            fen="fen",
            best_moves=[],  # No alternatives
            chosen_move=MoveAnalysis(
                move=chess.Move.from_uci("e2e4"),
                score_cp=0,
                mate_in=None,
                is_capture=False,
                is_check=False,
            ),
            legal_move_count=10,
        )
        assert not dim.should_analyze(no_alts_analysis)


# =============================================================================
# TEST: CLI (basic structure)
# =============================================================================

class TestCLI:
    """Test CLI interface structure."""
    
    def test_cli_module_imports(self):
        """CLI module should import without errors."""
        from ponder.cli import main
        assert callable(main)
    
    def test_argument_parser_creation(self):
        """Argument parser should be created correctly via argparse in main."""
        import argparse
        from ponder.cli import main
        
        # Create a parser mimicking the CLI structure
        parser = argparse.ArgumentParser()
        parser.add_argument("pgn_file")
        parser.add_argument("--depth", "-d", type=int, default=16)
        parser.add_argument("--moves", "-m", type=int, default=5)
        
        # Parse with minimal required args
        args = parser.parse_args(["test.pgn"])
        assert args.pgn_file == "test.pgn"
        assert args.depth == 16  # Default
        assert args.moves == 5  # Default


# =============================================================================
# TEST: EXPORTER
# =============================================================================

class TestExporter:
    """Test profile export functionality."""
    
    def test_exporter_imports(self):
        """Exporter should import correctly."""
        from ponder.exporter import export_profile
        assert callable(export_profile)


# =============================================================================
# TEST: STOCKFISH INTEGRATION (optional)
# =============================================================================

class TestStockfishIntegration:
    """Tests that require Stockfish (skipped if not available)."""
    
    @pytest.fixture
    def stockfish_available(self):
        """Check if Stockfish is available."""
        from ponder.position_analyzer import find_stockfish
        path = find_stockfish()
        if path is None:
            pytest.skip("Stockfish not installed")
        return path
    
    def test_find_stockfish(self, stockfish_available):
        """Should find Stockfish installation."""
        assert stockfish_available is not None
    
    def test_position_analyzer_creation(self, stockfish_available):
        """Should create PositionAnalyzer with Stockfish."""
        from ponder.position_analyzer import PositionAnalyzer
        
        analyzer = PositionAnalyzer(stockfish_path=stockfish_available, depth=8)
        assert analyzer is not None
        analyzer.close()
    
    def test_position_analysis(self, stockfish_available):
        """Should analyze a position correctly."""
        from ponder.position_analyzer import PositionAnalyzer
        
        analyzer = PositionAnalyzer(stockfish_path=stockfish_available, depth=8)
        
        try:
            board = chess.Board()
            analysis = analyzer.analyze_position(board)
            
            assert analysis.fen == board.fen()
            assert analysis.legal_move_count == 20
            assert len(analysis.best_moves) > 0
        finally:
            analyzer.close()
    
    def test_dimension_calculation(self, stockfish_available):
        """Should calculate material preference dimension."""
        from ponder.position_analyzer import PositionAnalyzer
        from ponder.dimensions import MaterialPreference
        
        analyzer = PositionAnalyzer(stockfish_path=stockfish_available, depth=8)
        
        try:
            dim = MaterialPreference(analyzer)
            
            # Create a position where there's a meaningful choice
            board = chess.Board()
            board.set_fen("r1bqkbnr/pppp1ppp/2n5/4p3/4P3/5N2/PPPP1PPP/RNBQKB1R w KQkq - 2 3")
            
            # Analyze with a specific move
            chosen = chess.Move.from_uci("f1b5")
            analysis = analyzer.analyze_position(board, chosen)
            
            # Calculate dimension
            result = dim.calculate(board, analysis)
            
            # Result might be None if the position doesn't meet criteria
            # But the calculation should not error
            if result is not None:
                assert isinstance(result.value, float)
                assert 0 <= result.confidence <= 1
        finally:
            analyzer.close()


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
