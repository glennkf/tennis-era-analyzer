import { useMemo, useState } from "react";
import { useDataset } from "./lib/dataset.js";
import WeightControls from "./components/WeightControls.jsx";
import Leaderboard from "./components/Leaderboard.jsx";
import EraTrendChart from "./components/EraTrendChart.jsx";
import PlayerComparisonChart from "./components/PlayerComparisonChart.jsx";
import StrengthCard from "./components/StrengthCard.jsx";
import MethodologyPanel from "./components/MethodologyPanel.jsx";

const DEFAULT_WEIGHTS = { peakElo: 35, seasonElo: 30, depthIndex: 20, volumeConfidence: 15 };

export default function App() {
  const { loading, error, players, playerSeasons, eraSummary, meta } = useDataset();
  const [weights, setWeights] = useState(DEFAULT_WEIGHTS);
  const [selectedIds, setSelectedIds] = useState([]);

  const toggleSelect = (id) => {
    setSelectedIds((prev) =>
      prev.includes(id) ? prev.filter((x) => x !== id) : prev.length >= 6 ? prev : [...prev, id]
    );
  };
  const removeSelected = (id) => setSelectedIds((prev) => prev.filter((x) => x !== id));

  const effectiveWeights = useMemo(
    () => (meta ? weights : DEFAULT_WEIGHTS),
    [meta, weights]
  );

  if (loading) {
    return (
      <div className="min-h-screen flex items-center justify-center text-slate-400 text-sm">
        Loading era-adjusted dataset…
      </div>
    );
  }

  if (error) {
    return (
      <div className="min-h-screen flex items-center justify-center text-rose-400 text-sm px-4 text-center">
        Failed to load data: {error}. Run the data engine first: <br />
        <code className="text-slate-400">
          cd data_engine && ./.venv/bin/python build_dataset.py
        </code>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-slate-950">
      <header className="border-b border-era-border bg-era-bg/80 backdrop-blur sticky top-0 z-10">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 py-4 flex items-center justify-between">
          <div>
            <h1 className="text-lg font-bold text-slate-100">Tennis Era Strength Analyzer</h1>
            <p className="text-xs text-slate-500">
              Cross-era ATP player comparison · {meta?.year_range?.[0]}–{meta?.year_range?.[1]}
            </p>
          </div>
          <div className="text-xs text-slate-500 hidden sm:block">
            {meta?.player_count?.toLocaleString()} players tracked
          </div>
        </div>
      </header>

      <main className="max-w-7xl mx-auto px-4 sm:px-6 py-6 space-y-6">
        <WeightControls weights={weights} onChange={setWeights} />

        <div className="grid grid-cols-1 lg:grid-cols-5 gap-6">
          <div className="lg:col-span-2">
            <Leaderboard
              players={players}
              playerSeasons={playerSeasons}
              weights={effectiveWeights}
              selectedIds={selectedIds}
              onToggleSelect={toggleSelect}
            />
          </div>
          <div className="lg:col-span-3 space-y-6">
            <PlayerComparisonChart
              players={players}
              playerSeasons={playerSeasons}
              selectedIds={selectedIds}
              weights={effectiveWeights}
            />
            <EraTrendChart eraSummary={eraSummary} />
          </div>
        </div>

        <StrengthCard
          players={players}
          playerSeasons={playerSeasons}
          selectedIds={selectedIds}
          weights={effectiveWeights}
          onRemove={removeSelected}
        />

        <MethodologyPanel meta={meta} />

        <footer className="text-center text-xs text-slate-600 pt-4 pb-8">
          Data: ATP match, ranking, and player records (1995–2026). All modeling runs offline in
          the Python data engine; this dashboard only blends precomputed components.
        </footer>
      </main>
    </div>
  );
}
