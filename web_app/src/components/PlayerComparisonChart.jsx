import { useMemo } from "react";
import {
  ResponsiveContainer,
  LineChart,
  Line,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  Legend,
} from "recharts";
import { computeEASS } from "../lib/scoring.js";

const PALETTE = ["#38bdf8", "#f472b6", "#a3e635", "#fbbf24", "#c084fc", "#fb7185"];

export default function PlayerComparisonChart({ players, playerSeasons, selectedIds, weights }) {
  const nameById = useMemo(() => new Map(players.map((p) => [p.player_id, p.name])), [players]);

  const { data, years } = useMemo(() => {
    if (selectedIds.length === 0) return { data: [], years: [] };
    const byYear = new Map();
    for (const row of playerSeasons) {
      if (!selectedIds.includes(row.player_id)) continue;
      const name = nameById.get(row.player_id) ?? `#${row.player_id}`;
      const score = computeEASS(row, weights);
      if (!byYear.has(row.year)) byYear.set(row.year, { year: row.year });
      byYear.get(row.year)[name] = Number(score.toFixed(2));
    }
    const sorted = [...byYear.values()].sort((a, b) => a.year - b.year);
    return { data: sorted, years: sorted.map((r) => r.year) };
  }, [playerSeasons, selectedIds, weights, nameById]);

  if (selectedIds.length === 0) {
    return (
      <div className="rounded-xl border border-era-border bg-era-panel p-5 flex items-center justify-center text-sm text-slate-500 h-[340px]">
        Select players from the leaderboard to compare their era-adjusted strength over time.
      </div>
    );
  }

  return (
    <div className="rounded-xl border border-era-border bg-era-panel p-5">
      <h2 className="text-sm font-semibold uppercase tracking-wide text-slate-300 mb-4">
        Cross-Era Comparison — EASS by Season
      </h2>
      <ResponsiveContainer width="100%" height={340}>
        <LineChart data={data} margin={{ top: 4, right: 12, bottom: 0, left: -12 }}>
          <CartesianGrid strokeDasharray="3 3" stroke="#233047" />
          <XAxis dataKey="year" tick={{ fill: "#94a3b8", fontSize: 11 }} />
          <YAxis domain={[0, 100]} tick={{ fill: "#94a3b8", fontSize: 11 }} />
          <Tooltip
            contentStyle={{ background: "#121a2e", border: "1px solid #233047", borderRadius: 8, fontSize: 12 }}
            labelStyle={{ color: "#e2e8f0" }}
          />
          <Legend wrapperStyle={{ fontSize: 12 }} />
          {selectedIds.map((id, i) => {
            const name = nameById.get(id) ?? `#${id}`;
            return (
              <Line
                key={id}
                type="monotone"
                dataKey={name}
                stroke={PALETTE[i % PALETTE.length]}
                dot={{ r: 2 }}
                strokeWidth={2}
                connectNulls
              />
            );
          })}
        </LineChart>
      </ResponsiveContainer>
    </div>
  );
}
