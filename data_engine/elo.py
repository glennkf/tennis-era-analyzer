"""Chronological Elo rating engine.

Ratings carry over year to year rather than resetting, which is what makes
cross-era comparison mathematically meaningful: every player from 1995
through 2026 sits in one connected comparison graph via the chain of
matches between them, rather than 32 disconnected per-year pools.
"""
import numpy as np
import pandas as pd

import config


def _k_factor(matches_played_before: int) -> float:
    """FiveThirtyEight-style dynamic K: large for newcomers, stable for veterans."""
    return max(config.K_FLOOR, config.K_NUMERATOR / (matches_played_before + config.K_OFFSET) ** config.K_EXPONENT)


def _expected_score(rating_a: float, rating_b: float) -> float:
    return 1.0 / (1.0 + 10 ** ((rating_b - rating_a) / 400.0))


def compute_elo(matches: pd.DataFrame) -> pd.DataFrame:
    """Walk matches in chronological order, updating a running Elo per player.

    Returns matches with four new columns: winner_elo_pre, loser_elo_pre,
    winner_elo_post, loser_elo_post (rating immediately before/after that match).
    """
    ratings: dict[int, float] = {}
    match_counts: dict[int, int] = {}

    n = len(matches)
    winner_elo_pre = np.empty(n)
    loser_elo_pre = np.empty(n)
    winner_elo_post = np.empty(n)
    loser_elo_post = np.empty(n)

    winner_ids = matches["winner_id"].to_numpy()
    loser_ids = matches["loser_id"].to_numpy()
    completed = matches["is_completed"].to_numpy()

    for i in range(n):
        w, l = int(winner_ids[i]), int(loser_ids[i])
        w_rating = ratings.get(w, config.INITIAL_ELO)
        l_rating = ratings.get(l, config.INITIAL_ELO)
        winner_elo_pre[i] = w_rating
        loser_elo_pre[i] = l_rating

        w_count = match_counts.get(w, 0)
        l_count = match_counts.get(l, 0)

        # Retirements/walkovers still reflect real relative strength info,
        # so they count for Elo, but at a dampened K to avoid over-crediting
        # a win that was not fully contested.
        damp = 1.0 if completed[i] else 0.5

        expected_w = _expected_score(w_rating, l_rating)
        k_w = _k_factor(w_count) * damp
        k_l = _k_factor(l_count) * damp

        new_w = w_rating + k_w * (1 - expected_w)
        new_l = l_rating + k_l * (0 - (1 - expected_w))

        ratings[w] = new_w
        ratings[l] = new_l
        match_counts[w] = w_count + 1
        match_counts[l] = l_count + 1

        winner_elo_post[i] = new_w
        loser_elo_post[i] = new_l

    out = matches.copy()
    out["winner_elo_pre"] = winner_elo_pre
    out["loser_elo_pre"] = loser_elo_pre
    out["winner_elo_post"] = winner_elo_post
    out["loser_elo_post"] = loser_elo_post
    return out


def final_ratings(matches_with_elo: pd.DataFrame) -> dict[int, float]:
    """Latest known Elo per player id, taken from their last match in the dataset."""
    w = matches_with_elo[["winner_id", "tourney_date", "winner_elo_post"]].rename(
        columns={"winner_id": "player_id", "winner_elo_post": "elo"}
    )
    l = matches_with_elo[["loser_id", "tourney_date", "loser_elo_post"]].rename(
        columns={"loser_id": "player_id", "loser_elo_post": "elo"}
    )
    both = pd.concat([w, l], ignore_index=True).sort_values("tourney_date")
    last = both.groupby("player_id").tail(1)
    return dict(zip(last["player_id"], last["elo"]))
