"""Aggregate match-level and Elo data into per-player, per-season stat lines."""
import numpy as np
import pandas as pd

import config


def _serve_return_stats(group_won: pd.DataFrame, group_lost: pd.DataFrame) -> dict:
    """Compute pooled serve/return percentages from matches won and lost.

    group_won: rows where this player is the winner (w_* columns are theirs).
    group_lost: rows where this player is the loser (l_* columns are theirs).
    """
    svpt = group_won["w_svpt"].sum() + group_lost["l_svpt"].sum()
    firstIn = group_won["w_1stIn"].sum() + group_lost["l_1stIn"].sum()
    firstWon = group_won["w_1stWon"].sum() + group_lost["l_1stWon"].sum()
    secondWon = group_won["w_2ndWon"].sum() + group_lost["l_2ndWon"].sum()
    ace = group_won["w_ace"].sum() + group_lost["l_ace"].sum()
    df_ = group_won["w_df"].sum() + group_lost["l_df"].sum()
    bpSaved = group_won["w_bpSaved"].sum() + group_lost["l_bpSaved"].sum()
    bpFaced = group_won["w_bpFaced"].sum() + group_lost["l_bpFaced"].sum()

    # Return points: points played on opponent's serve = opponent's svpt.
    opp_svpt = group_won["l_svpt"].sum() + group_lost["w_svpt"].sum()
    opp_firstIn = group_won["l_1stIn"].sum() + group_lost["w_1stIn"].sum()
    opp_firstWon = group_won["l_1stWon"].sum() + group_lost["w_1stWon"].sum()
    opp_secondWon = group_won["l_2ndWon"].sum() + group_lost["w_2ndWon"].sum()

    return_pts_won = (opp_firstIn - opp_firstWon) + ((opp_svpt - opp_firstIn) - opp_secondWon)

    def safe_div(a, b):
        return float(a / b) if b and not np.isnan(b) and b > 0 else None

    serve_pts_won = firstWon + secondWon
    return {
        "ace_pct": safe_div(ace, svpt),
        "double_fault_pct": safe_div(df_, svpt),
        "first_serve_in_pct": safe_div(firstIn, svpt),
        "first_serve_win_pct": safe_div(firstWon, firstIn),
        "second_serve_win_pct": safe_div(secondWon, svpt - firstIn),
        "break_points_saved_pct": safe_div(bpSaved, bpFaced),
        "serve_points_won_pct": safe_div(serve_pts_won, svpt),
        "return_points_won_pct": safe_div(return_pts_won, opp_svpt),
    }


def build_player_seasons(matches: pd.DataFrame) -> pd.DataFrame:
    """One row per (player_id, year) with results, Elo, and serve/return stats."""
    rows = []

    win_side = matches[[
        "winner_id", "winner_name", "year", "winner_elo_pre", "winner_elo_post", "is_completed",
    ]].rename(columns={"winner_id": "player_id", "winner_name": "name", "winner_elo_pre": "elo_pre", "winner_elo_post": "elo_post"})
    win_side["won"] = True

    lose_side = matches[[
        "loser_id", "loser_name", "year", "loser_elo_pre", "loser_elo_post", "is_completed",
    ]].rename(columns={"loser_id": "player_id", "loser_name": "name", "loser_elo_pre": "elo_pre", "loser_elo_post": "elo_post"})
    lose_side["won"] = False

    all_side = pd.concat([win_side, lose_side], ignore_index=True)

    # Running career-peak Elo, evaluated in chronological order across the
    # whole career (not just within a season), so seasons carry a true
    # "peak-to-date" figure.
    all_side = all_side.sort_values(["player_id", "year"])

    grouped = all_side.groupby(["player_id", "year"])
    season_summary = grouped.agg(
        name=("name", "last"),
        matches_played=("won", "size"),
        wins=("won", "sum"),
        season_elo_avg=("elo_pre", "mean"),
        season_elo_end=("elo_post", "last"),
    ).reset_index()
    season_summary["losses"] = season_summary["matches_played"] - season_summary["wins"]
    season_summary["win_pct"] = season_summary["wins"] / season_summary["matches_played"]

    # Career-peak Elo as of the end of each season.
    season_elo_track = season_summary.sort_values(["player_id", "year"])
    season_elo_track["peak_elo_to_date"] = season_elo_track.groupby("player_id")["season_elo_end"].cummax()
    season_summary = season_elo_track

    # Serve/return stat lines per player-season.
    stat_rows = []
    matches_by_year = matches.groupby("year")
    won_groups = matches.groupby(["winner_id", "year"])
    lost_groups = matches.groupby(["loser_id", "year"])

    won_keys = set(won_groups.groups.keys())
    lost_keys = set(lost_groups.groups.keys())
    empty = matches.iloc[0:0]

    for key in won_keys | lost_keys:
        player_id, year = key
        gw = won_groups.get_group(key) if key in won_keys else empty
        gl = lost_groups.get_group(key) if key in lost_keys else empty
        stats = _serve_return_stats(gw, gl)
        stats["player_id"] = player_id
        stats["year"] = year
        stat_rows.append(stats)

    stats_df = pd.DataFrame(stat_rows)
    season_summary = season_summary.merge(stats_df, on=["player_id", "year"], how="left")

    season_summary = season_summary[season_summary["matches_played"] >= config.MIN_SEASON_MATCHES]
    return season_summary.reset_index(drop=True)


def career_totals(player_seasons: pd.DataFrame) -> pd.DataFrame:
    agg = player_seasons.groupby("player_id").agg(
        name=("name", "last"),
        career_matches=("matches_played", "sum"),
        career_wins=("wins", "sum"),
        first_year=("year", "min"),
        last_year=("year", "max"),
        peak_elo=("season_elo_end", "max"),
    ).reset_index()
    agg["career_win_pct"] = agg["career_wins"] / agg["career_matches"]
    return agg
