"""Per-year era strength/depth indices.

Two independent signals are combined here:
  1. Elo depth: how tightly bunched the elite Elo pool is that year (a
     tighter spread means more players capable of beating the best).
  2. Official ranking-points baseline: ATP's own cross-era yardstick, taken
     from year-end rankings. Note the points system was revised in 2009, so
     absolute point values are not perfectly comparable pre/post reform --
     this index is exposed as a relative (min-max normalized) signal only.
"""
import numpy as np
import pandas as pd

import config


def build_era_summary(player_seasons: pd.DataFrame, year_end_rankings: pd.DataFrame) -> pd.DataFrame:
    pool = player_seasons[player_seasons["matches_played"] >= config.ERA_POOL_MIN_MATCHES]

    rows = []
    for year, g in pool.groupby("year"):
        elo_vals = g["season_elo_end"].dropna().sort_values(ascending=False)
        top_n = elo_vals.head(50)
        elo_top_mean = float(top_n.mean()) if len(top_n) else np.nan
        elo_top_std = float(top_n.std()) if len(top_n) > 1 else np.nan
        top_elo = float(elo_vals.iloc[0]) if len(elo_vals) else np.nan
        # Count of players within 150 Elo of the season's best -- a proxy
        # for "how many people could realistically beat #1 on a given day".
        within_band = int((elo_vals >= top_elo - 150).sum()) if len(elo_vals) else 0

        rows.append({
            "year": int(year),
            "active_players": int(len(g)),
            "total_matches": int(g["matches_played"].sum()),
            "elo_top50_mean": elo_top_mean,
            "elo_top50_std": elo_top_std,
            "contenders_within_150elo": within_band,
        })

    era = pd.DataFrame(rows).sort_values("year").reset_index(drop=True)

    if not year_end_rankings.empty:
        rank_pool = year_end_rankings[year_end_rankings["rank"] <= 50]
        pts = rank_pool.groupby("year")["points"].mean().rename("top50_avg_points").reset_index()
        era = era.merge(pts, on="year", how="left")
    else:
        era["top50_avg_points"] = np.nan

    # Normalize the raw signals to 0-100 so the frontend can blend them
    # without re-deriving statistics client-side.
    def minmax_100(series: pd.Series, invert: bool = False) -> pd.Series:
        s = series.astype(float)
        lo, hi = s.min(), s.max()
        if pd.isna(lo) or pd.isna(hi) or hi == lo:
            return pd.Series(np.full(len(s), 50.0), index=s.index)
        norm = (s - lo) / (hi - lo)
        if invert:
            norm = 1 - norm
        return norm * 100

    era["depth_index"] = (
        0.6 * minmax_100(era["elo_top50_std"], invert=True)
        + 0.4 * minmax_100(era["contenders_within_150elo"])
    )
    era["baseline_strength_index"] = minmax_100(era["top50_avg_points"])
    era["match_volume_index"] = minmax_100(era["total_matches"])

    return era
