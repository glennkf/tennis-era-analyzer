"""Serialize final DataFrames to the JSON assets the React app consumes."""
import json
from datetime import datetime, timezone

import numpy as np
import pandas as pd

import config


def _records(df: pd.DataFrame) -> list:
    clean = df.replace({np.nan: None})
    return json.loads(clean.to_json(orient="records"))


def write_json(obj, filename: str) -> None:
    config.OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    path = config.OUTPUT_DIR / filename
    with open(path, "w") as f:
        json.dump(obj, f, separators=(",", ":"))
    print(f"  wrote {path.relative_to(config.ROOT_DIR)} ({path.stat().st_size:,} bytes)")


def export_all(players_meta: pd.DataFrame, player_seasons: pd.DataFrame, era_summary: pd.DataFrame) -> None:
    write_json(_records(players_meta), "players.json")
    write_json(_records(player_seasons), "player_seasons.json")
    write_json(_records(era_summary), "era_summary.json")

    meta = {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "year_range": [int(era_summary["year"].min()), int(era_summary["year"].max())],
        "player_count": int(len(players_meta)),
        "player_season_count": int(len(player_seasons)),
        "default_weights": config.DEFAULT_WEIGHTS,
        "methodology": {
            "elo": "Chronological Elo rating carried continuously across 1995-2026 with a "
                   "FiveThirtyEight-style dynamic K-factor (K = max(16, 250/(matches+5)^0.4)), "
                   "so newer players' ratings move faster and veterans' stabilize. Retirements/"
                   "walkovers are counted at half weight.",
            "depth_index": "Blend of (a) inverse Elo spread among each season's top-50 pool and "
                            "(b) count of players within 150 Elo of that season's best -- higher "
                            "means the field was more competitive top-to-bottom.",
            "baseline_strength_index": "Mean year-end ATP ranking points across each season's top "
                                        "50 (official ATP data). Note: the ATP points system was "
                                        "revised in 2009, so this is exposed only as a relative, "
                                        "min-max normalized signal, not an absolute cross-era value.",
            "volume_confidence": "sqrt-scaled season match count, min-max normalized -- rewards "
                                  "durability/sample size without letting raw volume dominate.",
            "era_adjusted_strength_score": "Client-side weighted blend of peakElo_norm, "
                                            "seasonElo_norm, depthIndex_norm, and "
                                            "volumeConfidence_norm, all pre-normalized 0-100. "
                                            "Weights are user-adjustable in the dashboard.",
        },
    }
    write_json(meta, "meta.json")
