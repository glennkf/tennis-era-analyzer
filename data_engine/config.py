"""Shared configuration for the tennis era-strength data engine."""
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
DATA_SOURCE_DIR = ROOT_DIR
OUTPUT_DIR = ROOT_DIR / "web_app" / "public" / "data"

MATCH_FILE_GLOB = "atp_matches_[12][0-9][0-9][0-9].csv"

# A player-season must clear this many tour-level matches to be included in
# the exported dataset. Filters out one-off qualifiers/wildcards whose Elo
# is too noisy to be meaningful.
MIN_SEASON_MATCHES = 3
# A player must reach this many career matches to appear in players.json at all.
MIN_CAREER_MATCHES = 15

# Elo configuration
INITIAL_ELO = 1500.0
# Dynamic K-factor (FiveThirtyEight-style): rookies move fast, veterans are stable.
K_FLOOR = 16.0
K_NUMERATOR = 250.0
K_OFFSET = 5.0
K_EXPONENT = 0.4

# Era depth pool: only players active in a given season with at least this
# many matches that season count toward that season's depth/baseline stats.
ERA_POOL_MIN_MATCHES = 8

# Default blend weights for the client-side Era-Adjusted Strength Score.
# Frontend sliders override these at runtime; these are just the shipped
# defaults baked into the exported JSON for documentation purposes.
DEFAULT_WEIGHTS = {
    "peakElo": 0.35,
    "seasonElo": 0.30,
    "depthIndex": 0.20,
    "volumeConfidence": 0.15,
}
