import { useMemo, useState } from "react";
import { bestSeasonPerPlayer } from "../lib/scoring.js";

const PAGE_SIZE = 25;

export default function Leaderboard({ players, playerSeasons, weights, selectedIds, onToggleSelect }) {
  const [query, setQuery] = useState("");
  const [visibleCount, setVisibleCount] = useState(PAGE_SIZE);

  const ranked = useMemo(() => {
    const bestByPlayer = bestSeasonPerPlayer(playerSeasons, weights);
    const rows = players
      .map((p) => {
        const best = bestByPlayer.get(p.player_id);
        return best ? { ...p, bestSeason: best } : null;
      })
      .filter(Boolean)
      .sort((a, b) => b.bestSeason.eass - a.bestSeason.eass);
    return rows;
  }, [players, playerSeasons, weights]);

  const filtered = useMemo(() => {
    if (!query.trim()) return ranked;
    const q = query.toLowerCase();
    return ranked.filter((p) => p.name?.toLowerCase().includes(q));
  }, [ranked, query]);

  return (
    <div className="rounded-xl border border-era-border bg-era-panel p-5 flex flex-col h-full">
      <div className="flex items-center justify-between mb-3 gap-3">
        <h2 className="text-sm font-semibold uppercase tracking-wide text-slate-300">Leaderboard</h2>
        <input
          type="text"
          placeholder="Search player…"
          value={query}
          onChange={(e) => {
            setQuery(e.target.value);
            setVisibleCount(PAGE_SIZE);
          }}
          className="bg-slate-900 border border-era-border rounded-md px-2 py-1 text-xs text-slate-200 placeholder-slate-500 focus:outline-none focus:ring-1 focus:ring-sky-500"
        />
      </div>
      <div className="overflow-y-auto flex-1 -mx-2 px-2" style={{ maxHeight: 520 }}>
        <table className="w-full text-sm">
          <thead className="sticky top-0 bg-era-panel">
            <tr className="text-left text-xs text-slate-500 border-b border-era-border">
              <th className="py-1.5 pr-2 w-8">#</th>
              <th className="py-1.5 pr-2">Player</th>
              <th className="py-1.5 pr-2 text-right">EASS</th>
              <th className="py-1.5 pr-2 text-right hidden sm:table-cell">Peak Elo</th>
              <th className="py-1.5 pr-2 text-right hidden md:table-cell">Best Yr</th>
              <th className="py-1.5 pl-2 text-right hidden md:table-cell">Span</th>
            </tr>
          </thead>
          <tbody>
            {filtered.slice(0, visibleCount).map((p, i) => {
              const active = selectedIds.includes(p.player_id);
              return (
                <tr
                  key={p.player_id}
                  onClick={() => onToggleSelect(p.player_id)}
                  className={`cursor-pointer border-b border-era-border/50 transition-colors ${
                    active ? "bg-sky-500/10" : "hover:bg-slate-800/50"
                  }`}
                >
                  <td className="py-1.5 pr-2 text-slate-500">{i + 1}</td>
                  <td className="py-1.5 pr-2">
                    <span className={active ? "text-sky-400 font-medium" : "text-slate-200"}>{p.name}</span>
                    {p.ioc && <span className="ml-2 text-xs text-slate-500">{p.ioc}</span>}
                  </td>
                  <td className="py-1.5 pr-2 text-right font-mono text-sky-300">
                    {p.bestSeason.eass.toFixed(1)}
                  </td>
                  <td className="py-1.5 pr-2 text-right font-mono text-slate-400 hidden sm:table-cell">
                    {Math.round(p.peak_elo)}
                  </td>
                  <td className="py-1.5 pr-2 text-right text-slate-400 hidden md:table-cell">
                    {p.bestSeason.year}
                  </td>
                  <td className="py-1.5 pl-2 text-right text-slate-500 hidden md:table-cell">
                    {p.first_year}–{p.last_year}
                  </td>
                </tr>
              );
            })}
          </tbody>
        </table>
        {visibleCount < filtered.length && (
          <button
            onClick={() => setVisibleCount((c) => c + PAGE_SIZE)}
            className="w-full mt-2 py-1.5 text-xs text-slate-400 hover:text-sky-400 border border-dashed border-era-border rounded-md"
          >
            Show more ({filtered.length - visibleCount} remaining)
          </button>
        )}
      </div>
      <p className="mt-3 text-xs text-slate-500">
        Click a row to add/remove that player from the comparison panel. Ranking uses each
        player's single best season under the current weights.
      </p>
    </div>
  );
}
