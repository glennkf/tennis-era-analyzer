"""Load and normalize raw ATP match CSVs into a single chronological DataFrame.

This module is the only place that touches the raw CSV files. Everything
downstream operates on the tidy DataFrame this returns.
"""
import glob
import os

import numpy as np
import pandas as pd

import config

# Columns we depend on; anything else in the source files is carried through
# but not required. Stat columns are optional because older seasons in the
# Sackmann-format dataset sometimes omit serve/return detail.
REQUIRED_COLUMNS = [
    "tourney_id", "tourney_name", "surface", "tourney_date", "match_num",
    "winner_id", "winner_name", "loser_id", "loser_name", "score", "best_of", "round",
]
OPTIONAL_NUMERIC_COLUMNS = [
    "winner_age", "loser_age", "winner_ht", "loser_ht",
    "winner_rank", "winner_rank_points", "loser_rank", "loser_rank_points",
    "minutes",
    "w_ace", "w_df", "w_svpt", "w_1stIn", "w_1stWon", "w_2ndWon", "w_SvGms", "w_bpSaved", "w_bpFaced",
    "l_ace", "l_df", "l_svpt", "l_1stIn", "l_1stWon", "l_2ndWon", "l_SvGms", "l_bpSaved", "l_bpFaced",
]
OPTIONAL_STRING_COLUMNS = ["winner_hand", "loser_hand", "winner_ioc", "loser_ioc", "tourney_level"]


def _load_one(path: str) -> pd.DataFrame:
    df = pd.read_csv(path, low_memory=False)
    missing_required = [c for c in REQUIRED_COLUMNS if c not in df.columns]
    if missing_required:
        raise ValueError(f"{os.path.basename(path)} is missing required columns: {missing_required}")

    for col in OPTIONAL_NUMERIC_COLUMNS:
        if col not in df.columns:
            df[col] = np.nan
    for col in OPTIONAL_STRING_COLUMNS:
        if col not in df.columns:
            df[col] = None

    df["source_file"] = os.path.basename(path)
    return df


def load_matches() -> pd.DataFrame:
    """Load every atp_matches_YYYY.csv into one sorted, cleaned DataFrame."""
    pattern = os.path.join(config.DATA_SOURCE_DIR, config.MATCH_FILE_GLOB)
    paths = sorted(glob.glob(pattern))
    if not paths:
        raise FileNotFoundError(f"No match files found matching {pattern}")

    frames = [_load_one(p) for p in paths]
    matches = pd.concat(frames, ignore_index=True)

    # Drop unplayed/walkover-only rows with no identifiable players.
    matches = matches.dropna(subset=["winner_id", "loser_id", "tourney_date"])
    matches["winner_id"] = matches["winner_id"].astype(int)
    matches["loser_id"] = matches["loser_id"].astype(int)

    matches["tourney_date"] = pd.to_datetime(
        matches["tourney_date"].astype(int).astype(str), format="%Y%m%d", errors="coerce"
    )
    matches = matches.dropna(subset=["tourney_date"])
    matches["year"] = matches["tourney_date"].dt.year

    # Exclude retirements/walkovers/defaults from Elo-relevant volume noise,
    # but keep them in raw counts by flagging rather than dropping.
    score_str = matches["score"].astype(str)
    matches["is_completed"] = ~score_str.str.contains(
        "RET|W/O|WEA|DEF|ABN", case=False, regex=True, na=False
    )

    matches["match_num"] = pd.to_numeric(matches["match_num"], errors="coerce").fillna(0)
    matches = matches.sort_values(["tourney_date", "tourney_id", "match_num"]).reset_index(drop=True)

    return matches


if __name__ == "__main__":
    df = load_matches()
    print(f"Loaded {len(df):,} matches spanning {df['year'].min()}-{df['year'].max()}")
    print(f"Unique players: {pd.unique(df[['winner_id', 'loser_id']].values.ravel()).size:,}")
