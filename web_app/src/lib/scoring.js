/**
 * Client-side blend of the precomputed 0-100 components into a single
 * Era-Adjusted Strength Score (EASS). All statistical work (Elo, era depth,
 * normalization) already happened in the Python data engine -- this is
 * intentionally just a weighted sum so the sliders can recompute instantly.
 */
export const WEIGHT_KEYS = ["peakElo", "seasonElo", "depthIndex", "volumeConfidence"];

export const WEIGHT_LABELS = {
  peakElo: "Peak Elo (career-high to date)",
  seasonElo: "Season Elo",
  depthIndex: "Era Depth",
  volumeConfidence: "Match Volume Confidence",
};

const FIELD_BY_KEY = {
  peakElo: "peakElo_norm",
  seasonElo: "seasonElo_norm",
  depthIndex: "depthIndex_norm",
  volumeConfidence: "volumeConfidence_norm",
};

export function normalizeWeights(weights) {
  const total = WEIGHT_KEYS.reduce((sum, k) => sum + (weights[k] ?? 0), 0);
  if (total <= 0) return Object.fromEntries(WEIGHT_KEYS.map((k) => [k, 1 / WEIGHT_KEYS.length]));
  return Object.fromEntries(WEIGHT_KEYS.map((k) => [k, (weights[k] ?? 0) / total]));
}

export function computeEASS(seasonRow, weights) {
  const norm = normalizeWeights(weights);
  let score = 0;
  for (const key of WEIGHT_KEYS) {
    const value = seasonRow[FIELD_BY_KEY[key]];
    score += (value ?? 0) * norm[key];
  }
  return score;
}

/** For each player, the season (row) that maximizes EASS under the given weights. */
export function bestSeasonPerPlayer(playerSeasons, weights) {
  const best = new Map();
  for (const row of playerSeasons) {
    const score = computeEASS(row, weights);
    const prev = best.get(row.player_id);
    if (!prev || score > prev.score) {
      best.set(row.player_id, { ...row, eass: score });
    }
  }
  return best;
}
