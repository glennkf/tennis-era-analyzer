"""Normalize component scores to 0-100 so the frontend can blend them live.

The frontend does no statistics of its own -- it just computes a weighted
sum of these precomputed components using user-adjustable sliders. All the
actual modeling happens here, once, in Python.
"""
import numpy as np
import pandas as pd


def _minmax_100(series: pd.Series) -> pd.Series:
    s = series.astype(float)
    lo, hi = s.min(), s.max()
    if pd.isna(lo) or pd.isna(hi) or hi == lo:
        return pd.Series(np.full(len(s), 50.0), index=s.index)
    return (s - lo) / (hi - lo) * 100


def attach_scoring_components(player_seasons: pd.DataFrame, era_summary: pd.DataFrame) -> pd.DataFrame:
    df = player_seasons.copy()

    df["peakElo_norm"] = _minmax_100(df["peak_elo_to_date"])
    df["seasonElo_norm"] = _minmax_100(df["season_elo_end"])

    # sqrt-scale match volume so a 90-match season doesn't dominate a
    # 60-match season nearly 1.5x as much -- diminishing returns on volume.
    df["volumeConfidence_norm"] = _minmax_100(np.sqrt(df["matches_played"]))

    era_lookup = era_summary.set_index("year")["depth_index"]
    df["depthIndex_norm"] = df["year"].map(era_lookup).fillna(50.0)

    return df
