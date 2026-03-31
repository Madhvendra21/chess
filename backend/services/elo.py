"""
Standard ELO rating system.
K=32 for all players (can be tuned per rating band later).
"""

K = 32


def expected(rating_a: int, rating_b: int) -> float:
    return 1.0 / (1.0 + 10 ** ((rating_b - rating_a) / 400))


def new_ratings(
    white_elo: int, black_elo: int, result: str
) -> tuple[int, int]:
    """
    result: '1-0' | '0-1' | '1/2-1/2'
    Returns (new_white_elo, new_black_elo)
    """
    score_map = {"1-0": (1.0, 0.0), "0-1": (0.0, 1.0), "1/2-1/2": (0.5, 0.5)}
    score_w, score_b = score_map[result]

    exp_w = expected(white_elo, black_elo)
    exp_b = expected(black_elo, white_elo)

    new_w = round(white_elo + K * (score_w - exp_w))
    new_b = round(black_elo + K * (score_b - exp_b))
    return new_w, new_b


def elo_delta(before: int, after: int) -> str:
    """Returns '+12', '-8', '0' for display."""
    d = after - before
    return f"+{d}" if d > 0 else str(d)