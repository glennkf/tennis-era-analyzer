"""Loaders for the player registry and historical weekly rankings.

Rankings give us an official, Elo-independent signal for era baseline
strength (ranking points are ATP's own cross-era yardstick), which we blend
with the match-derived Elo depth index in era.py.
"""
import glob
import os

import numpy as np
import pandas as pd

import config

PLAYERS_FILE = "atp_players.csv"
RANKINGS_GLOB = "atp_rankings_*.csv"


def load_players() -> pd.DataFrame:
    path = os.path.join(config.DATA_SOURCE_DIR, PLAYERS_FILE)
    if not os.path.exists(path):
        return pd.DataFrame(columns=["player_id", "name_first", "name_last", "hand", "dob", "ioc", "height"])

    df = pd.read_csv(path, low_memory=False)
    id_col = "player_id" if "player_id" in df.columns else df.columns[0]
    df = df.rename(columns={id_col: "player_id"})
    df["player_id"] = pd.to_numeric(df["player_id"], errors="coerce")
    df = df.dropna(subset=["player_id"])
    df["player_id"] = df["player_id"].astype(int)

    if "dob" in df.columns:
        df["dob"] = pd.to_datetime(df["dob"].astype("Int64").astype(str), format="%Y%m%d", errors="coerce")

    for col in ["name_first", "name_last", "hand", "ioc", "height"]:
        if col not in df.columns:
            df[col] = None

    return df.drop_duplicates(subset=["player_id"])


def load_rankings() -> pd.DataFrame:
    """Concatenate every atp_rankings_*.csv (decade shards + current) into one frame."""
    pattern = os.path.join(config.DATA_SOURCE_DIR, RANKINGS_GLOB)
    paths = sorted(glob.glob(pattern))
    if not paths:
        return pd.DataFrame(columns=["ranking_date", "rank", "player_id", "points", "year"])

    frames = []
    for path in paths:
        df = pd.read_csv(path, low_memory=False)
        player_col = "player" if "player" in df.columns else "player_id"
        df = df.rename(columns={player_col: "player_id"})
        keep = [c for c in ["ranking_date", "rank", "player_id", "points"] if c in df.columns]
        frames.append(df[keep])

    rankings = pd.concat(frames, ignore_index=True)
    rankings["player_id"] = pd.to_numeric(rankings["player_id"], errors="coerce")
    rankings["rank"] = pd.to_numeric(rankings["rank"], errors="coerce")
    rankings["points"] = pd.to_numeric(rankings.get("points"), errors="coerce")
    rankings = rankings.dropna(subset=["player_id", "rank", "ranking_date"])
    rankings["player_id"] = rankings["player_id"].astype(int)

    rankings["ranking_date"] = pd.to_datetime(
        rankings["ranking_date"].astype(int).astype(str), format="%Y%m%d", errors="coerce"
    )
    rankings = rankings.dropna(subset=["ranking_date"])
    rankings["year"] = rankings["ranking_date"].dt.year
    return rankings


def year_end_rankings(rankings: pd.DataFrame) -> pd.DataFrame:
    """Each player's last ranking snapshot within each calendar year."""
    if rankings.empty:
        return pd.DataFrame(columns=["player_id", "year", "rank", "points"])
    ordered = rankings.sort_values("ranking_date")
    last = ordered.groupby(["player_id", "year"], as_index=False).tail(1)
    return last[["player_id", "year", "rank", "points"]].reset_index(drop=True)


def career_best_rank(rankings: pd.DataFrame) -> pd.Series:
    """Player's single best (lowest-number) rank ever achieved."""
    if rankings.empty:
        return pd.Series(dtype=float)
    return rankings.groupby("player_id")["rank"].min()
