import { useEffect, useState } from "react";

const BASE = import.meta.env.BASE_URL + "data/";

async function fetchJson(name) {
  const res = await fetch(BASE + name);
  if (!res.ok) throw new Error(`Failed to load ${name}: ${res.status}`);
  return res.json();
}

/**
 * Loads the four JSON assets produced by data_engine/build_dataset.py.
 * Returns { loading, error, players, playerSeasons, eraSummary, meta }.
 */
export function useDataset() {
  const [state, setState] = useState({
    loading: true,
    error: null,
    players: [],
    playerSeasons: [],
    eraSummary: [],
    meta: null,
  });

  useEffect(() => {
    let cancelled = false;
    Promise.all([
      fetchJson("players.json"),
      fetchJson("player_seasons.json"),
      fetchJson("era_summary.json"),
      fetchJson("meta.json"),
    ])
      .then(([players, playerSeasons, eraSummary, meta]) => {
        if (cancelled) return;
        setState({ loading: false, error: null, players, playerSeasons, eraSummary, meta });
      })
      .catch((err) => {
        if (cancelled) return;
        setState((s) => ({ ...s, loading: false, error: err.message }));
      });
    return () => {
      cancelled = true;
    };
  }, []);

  return state;
}
