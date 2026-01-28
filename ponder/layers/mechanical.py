"""
Layer 1: Mechanical Properties

Direct computations from board state - no search required.
These are intrinsic position properties that can be computed deterministically.
"""

import chess


# =============================================================================
# CONSTANTS
# =============================================================================

# Standard piece values in centipawns
PIECE_VALUES = {
    chess.PAWN: 100,
    chess.KNIGHT: 320,
    chess.BISHOP: 330,
    chess.ROOK: 500,
    chess.QUEEN: 900,
    chess.KING: 0,
}

# Simplified piece values (1-9 scale) for relative comparisons
PIECE_VALUES_SIMPLE = {
    chess.PAWN: 1,
    chess.KNIGHT: 3,
    chess.BISHOP: 3,
    chess.ROOK: 5,
    chess.QUEEN: 9,
    chess.KING: 100,  # Effectively infinite
}


# =============================================================================
# MATERIAL PROPERTIES
# =============================================================================

def count_material(board: chess.Board, color: chess.Color) -> int:
    """
    Count total material for a color in centipawns.
    
    Args:
        board: Current board position
        color: Which side to count material for
        
    Returns:
        Total material value in centipawns
    """
    total = 0
    for piece_type in chess.PIECE_TYPES:
        count = len(board.pieces(piece_type, color))
        total += count * PIECE_VALUES[piece_type]
    return total


def material_balance(board: chess.Board, perspective: chess.Color) -> int:
    """
    Get material balance from perspective of given color.
    
    Args:
        board: Current board position
        perspective: Which side's perspective (positive = ahead)
        
    Returns:
        Material difference in centipawns (positive = perspective is ahead)
    """
    our_material = count_material(board, perspective)
    opp_material = count_material(board, not perspective)
    return our_material - opp_material


# =============================================================================
# MOBILITY PROPERTIES
# =============================================================================

def count_legal_moves(board: chess.Board) -> int:
    """
    Count total legal moves for the side to move.
    
    Args:
        board: Current board position
        
    Returns:
        Number of legal moves available
    """
    return len(list(board.legal_moves))


def count_piece_activity(board: chess.Board, color: chess.Color) -> int:
    """
    Count squares controlled by pieces (not pawns).
    
    This measures how "active" the pieces are - more attacked squares
    means more influence over the board.
    
    Args:
        board: Current board position
        color: Which side to measure activity for
        
    Returns:
        Total squares attacked by non-pawn pieces
    """
    activity = 0
    for square in chess.SQUARES:
        piece = board.piece_at(square)
        if piece and piece.color == color and piece.piece_type != chess.PAWN:
            activity += len(board.attacks(square))
    return activity


# =============================================================================
# TENSION PROPERTIES
# =============================================================================

def count_tension_points(board: chess.Board) -> int:
    """
    Count tension points in the position.
    
    Tension exists when:
    - A piece is attacked AND defended (capture would be contested)
    - Pawns can capture each other (pawn tension)
    
    High tension = complex, unresolved position
    
    Args:
        board: Current board position
        
    Returns:
        Number of tension points
    """
    tension = 0
    
    # Count pieces under attack that are defended
    for square in chess.SQUARES:
        piece = board.piece_at(square)
        if piece is None:
            continue
        
        attackers = board.attackers(not piece.color, square)
        defenders = board.attackers(piece.color, square)
        
        # Tension exists when piece is attacked AND defended
        if attackers and defenders:
            tension += 1
    
    # Count pawn tension (pawns that can capture each other)
    for square in chess.SQUARES:
        piece = board.piece_at(square)
        if piece and piece.piece_type == chess.PAWN:
            rank = chess.square_rank(square)
            file = chess.square_file(square)
            
            direction = 1 if piece.color == chess.WHITE else -1
            for file_delta in [-1, 1]:
                new_file = file + file_delta
                new_rank = rank + direction
                if 0 <= new_file <= 7 and 0 <= new_rank <= 7:
                    target_sq = chess.square(new_file, new_rank)
                    target = board.piece_at(target_sq)
                    if target and target.piece_type == chess.PAWN and target.color != piece.color:
                        tension += 1
    
    return tension


def count_pieces(board: chess.Board) -> int:
    """
    Count total pieces on board (excluding kings).
    
    Useful for detecting simplification.
    
    Args:
        board: Current board position
        
    Returns:
        Total non-king pieces
    """
    count = 0
    for piece_type in [chess.PAWN, chess.KNIGHT, chess.BISHOP, chess.ROOK, chess.QUEEN]:
        count += len(board.pieces(piece_type, chess.WHITE))
        count += len(board.pieces(piece_type, chess.BLACK))
    return count


# =============================================================================
# KING SAFETY PROPERTIES
# =============================================================================

def count_king_zone_attackers(board: chess.Board, color: chess.Color) -> int:
    """
    Count enemy pieces attacking squares near the king.
    
    Args:
        board: Current board position
        color: Which king to evaluate safety for
        
    Returns:
        Number of attacks on king zone squares
    """
    king_sq = board.king(color)
    if king_sq is None:
        return 0
    
    # King zone = squares the king attacks + king square
    king_zone = chess.SquareSet(chess.BB_KING_ATTACKS[king_sq])
    king_zone.add(king_sq)
    
    attackers = 0
    for sq in king_zone:
        attackers += len(board.attackers(not color, sq))
    
    return attackers


def king_safety_score(board: chess.Board, color: chess.Color) -> float:
    """
    Compute a king safety score (higher = safer).
    
    Factors:
    - Attackers near king (negative)
    - Castling rights (positive)
    - Pawn shield (positive)
    
    Args:
        board: Current board position
        color: Which king to evaluate
        
    Returns:
        Safety score (typically 0-10, higher = safer)
    """
    score = 5.0  # Base score
    
    # Penalize attackers
    attackers = count_king_zone_attackers(board, color)
    score -= attackers * 0.5
    
    # Bonus for castling rights
    if board.has_kingside_castling_rights(color):
        score += 0.5
    if board.has_queenside_castling_rights(color):
        score += 0.3
    
    # Check pawn shield (simplified)
    king_sq = board.king(color)
    if king_sq is not None:
        king_file = chess.square_file(king_sq)
        king_rank = chess.square_rank(king_sq)
        
        # Look for friendly pawns in front of king
        pawn_direction = 1 if color == chess.WHITE else -1
        shield_rank = king_rank + pawn_direction
        
        if 0 <= shield_rank <= 7:
            for f in [king_file - 1, king_file, king_file + 1]:
                if 0 <= f <= 7:
                    sq = chess.square(f, shield_rank)
                    piece = board.piece_at(sq)
                    if piece and piece.piece_type == chess.PAWN and piece.color == color:
                        score += 0.3
    
    return max(0, score)


def estimate_position_volatility(board: chess.Board) -> float:
    """
    Estimate how volatile/sharp a position is.
    
    High volatility = tactical, double-edged
    Low volatility = quiet, stable
    
    Args:
        board: Current board position
        
    Returns:
        Volatility score (higher = more volatile)
    """
    volatility = 0.0
    
    for color in [chess.WHITE, chess.BLACK]:
        # King danger contributes to volatility
        attackers = count_king_zone_attackers(board, color)
        volatility += attackers * 0.5
        
        # Lost castling rights = potentially exposed king
        if not board.has_kingside_castling_rights(color):
            volatility += 0.3
        if not board.has_queenside_castling_rights(color):
            volatility += 0.2
    
    # More pieces = more tactical potential
    piece_count = count_pieces(board)
    if piece_count > 24:
        volatility += 1.0
    elif piece_count > 16:
        volatility += 0.5
    
    return volatility


# =============================================================================
# PAWN STRUCTURE PROPERTIES
# =============================================================================

def count_doubled_pawns(board: chess.Board, color: chess.Color) -> int:
    """
    Count doubled pawns (multiple pawns on same file).
    
    Args:
        board: Current board position
        color: Which side to count for
        
    Returns:
        Number of "extra" pawns on files (1 doubled pair = 1)
    """
    doubled = 0
    for file in range(8):
        pawns_on_file = 0
        for rank in range(8):
            sq = chess.square(file, rank)
            piece = board.piece_at(sq)
            if piece and piece.piece_type == chess.PAWN and piece.color == color:
                pawns_on_file += 1
        if pawns_on_file > 1:
            doubled += pawns_on_file - 1
    return doubled


def count_isolated_pawns(board: chess.Board, color: chess.Color) -> int:
    """
    Count isolated pawns (no friendly pawns on adjacent files).
    
    Args:
        board: Current board position
        color: Which side to count for
        
    Returns:
        Number of isolated pawns
    """
    isolated = 0
    pawn_files = set()
    
    # Find all files with pawns
    for file in range(8):
        for rank in range(8):
            sq = chess.square(file, rank)
            piece = board.piece_at(sq)
            if piece and piece.piece_type == chess.PAWN and piece.color == color:
                pawn_files.add(file)
    
    # Check each file for neighbors
    for file in pawn_files:
        has_neighbor = False
        if file > 0 and (file - 1) in pawn_files:
            has_neighbor = True
        if file < 7 and (file + 1) in pawn_files:
            has_neighbor = True
        if not has_neighbor:
            isolated += 1
    
    return isolated


def count_backward_pawns(board: chess.Board, color: chess.Color) -> int:
    """
    Count backward pawns (can't be supported by other pawns).
    
    A pawn is backward if no friendly pawn can advance to support it.
    
    Args:
        board: Current board position
        color: Which side to count for
        
    Returns:
        Number of backward pawns
    """
    backward = 0
    direction = 1 if color == chess.WHITE else -1
    
    for file in range(8):
        for rank in range(8):
            sq = chess.square(file, rank)
            piece = board.piece_at(sq)
            if not (piece and piece.piece_type == chess.PAWN and piece.color == color):
                continue
            
            # Check if any friendly pawn can support this one
            can_be_supported = False
            for adj_file in [file - 1, file + 1]:
                if adj_file < 0 or adj_file > 7:
                    continue
                # Look behind for supporting pawns
                for check_rank in range(rank - direction, -1 if direction == 1 else 8, -direction):
                    if check_rank < 0 or check_rank > 7:
                        break
                    check_sq = chess.square(adj_file, check_rank)
                    check_piece = board.piece_at(check_sq)
                    if check_piece and check_piece.piece_type == chess.PAWN and check_piece.color == color:
                        can_be_supported = True
                        break
                if can_be_supported:
                    break
            
            if not can_be_supported:
                backward += 1
    
    return backward


def count_weak_squares(board: chess.Board, color: chess.Color) -> int:
    """
    Count weak central squares (holes in pawn structure).
    
    A square is weak if no pawn can control it.
    
    Args:
        board: Current board position
        color: Which side to evaluate for
        
    Returns:
        Number of weak central squares
    """
    weak = 0
    
    # Key squares to check (center)
    center_squares = [chess.E4, chess.D4, chess.E5, chess.D5]
    
    for sq in center_squares:
        file = chess.square_file(sq)
        rank = chess.square_rank(sq)
        
        can_be_controlled = False
        direction = -1 if color == chess.WHITE else 1
        
        for adj_file in [file - 1, file + 1]:
            if adj_file < 0 or adj_file > 7:
                continue
            pawn_rank = rank + direction
            if 0 <= pawn_rank <= 7:
                pawn_sq = chess.square(adj_file, pawn_rank)
                piece = board.piece_at(pawn_sq)
                if piece and piece.piece_type == chess.PAWN and piece.color == color:
                    can_be_controlled = True
                    break
        
        if not can_be_controlled:
            weak += 1
    
    return weak


def pawn_structure_score(board: chess.Board, color: chess.Color) -> float:
    """
    Compute overall pawn structure quality score.
    
    Higher = better structure (fewer weaknesses).
    
    Args:
        board: Current board position
        color: Which side to evaluate
        
    Returns:
        Structure score (typically 5-10 for healthy, lower for damaged)
    """
    score = 10.0  # Base score for perfect structure
    
    score -= count_doubled_pawns(board, color) * 1.5
    score -= count_isolated_pawns(board, color) * 1.0
    score -= count_backward_pawns(board, color) * 0.8
    score -= count_weak_squares(board, color) * 0.5
    
    return score


# =============================================================================
# THREAT PROPERTIES
# =============================================================================

def count_threats(board: chess.Board, color: chess.Color) -> int:
    """
    Count pieces attacking equal or higher value enemy pieces.
    
    A "threat" is when our piece attacks something worth as much or more.
    
    Args:
        board: Current board position
        color: Which side's threats to count
        
    Returns:
        Number of threats
    """
    threats = 0
    
    for square in chess.SQUARES:
        piece = board.piece_at(square)
        if piece is None or piece.color != color:
            continue
        
        my_value = PIECE_VALUES_SIMPLE[piece.piece_type]
        
        # Check what this piece attacks
        for target_sq in board.attacks(square):
            target = board.piece_at(target_sq)
            if target and target.color != color:
                target_value = PIECE_VALUES_SIMPLE[target.piece_type]
                # Threat = attacking something of equal or higher value
                if target_value >= my_value:
                    threats += 1
    
    return threats
