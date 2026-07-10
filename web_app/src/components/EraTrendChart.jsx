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

const SERIES = [
  { key: "depth_index", color: "#38bdf8", label: "Depth Index" },
  { key: "baseline_strength_index", color: "#f472b6", label: "Baseline Strength (ranking pts)" },
  { key: "match_volume_index", color: "#a3e635", label: "Match Volume" },
];

export default function EraTrendChart({ eraSummary }) {
  return (
    <div className="rounded-xl border border-era-border bg-era-panel p-5">
      <h2 className="text-sm font-semibold uppercase tracking-wide text-slate-300 mb-4">
        Historical Era Trends
      </h2>
      <ResponsiveContainer width="100%" height={280}>
        <LineChart data={eraSummary} margin={{ top: 4, right: 12, bottom: 0, left: -12 }}>
          <CartesianGrid strokeDasharray="3 3" stroke="#233047" />
          <XAxis dataKey="year" tick={{ fill: "#94a3b8", fontSize: 11 }} />
          <YAxis domain={[0, 100]} tick={{ fill: "#94a3b8", fontSize: 11 }} />
          <Tooltip
            contentStyle={{ background: "#121a2e", border: "1px solid #233047", borderRadius: 8, fontSize: 12 }}
            labelStyle={{ color: "#e2e8f0" }}
          />
          <Legend wrapperStyle={{ fontSize: 12 }} />
          {SERIES.map((s) => (
            <Line
              key={s.key}
              type="monotone"
              dataKey={s.key}
              name={s.label}
              stroke={s.color}
              dot={false}
              strokeWidth={2}
            />
          ))}
        </LineChart>
      </ResponsiveContainer>
      <p className="mt-2 text-xs text-slate-500">
        Depth Index: how tightly bunched the top-50 Elo pool was that year (higher = more
        competitive). Baseline Strength: mean year-end ATP ranking points of the top 50 (points
        system revised in 2009 — relative signal only). Match Volume: total tour-level matches
        played that season.
      </p>
    </div>
  );
}
