import { bestSeasonPerPlayer } from "../lib/scoring.js";

const PALETTE = ["#38bdf8", "#f472b6", "#a3e635", "#fbbf24", "#c084fc", "#fb7185"];

function pct(v) {
  return v == null ? "—" : `${(v * 100).toFixed(1)}%`;
}

export default function StrengthCard({ players, playerSeasons, selectedIds, weights, onRemove }) {
  if (selectedIds.length === 0) return null;

  const bestByPlayer = bestSeasonPerPlayer(playerSeasons, weights);
  const playerById = new Map(players.map((p) => [p.player_id, p]));

  return (
    <div className="grid grid-cols-1 sm:grid-cols-2 xl:grid-cols-3 gap-4">
      {selectedIds.map((id, i) => {
        const p = playerById.get(id);
        const best = bestByPlayer.get(id);
        if (!p || !best) return null;
        const color = PALETTE[i % PALETTE.length];
        return (
          <div
            key={id}
            className="rounded-xl border border-era-border bg-era-panel p-4 relative"
            style={{ borderLeftColor: color, borderLeftWidth: 3 }}
          >
            <button
              onClick={() => onRemove(id)}
              className="absolute top-3 right-3 text-slate-500 hover:text-rose-400 text-xs"
              aria-label="Remove"
            >
              ✕
            </button>
            <div className="text-base font-semibold text-slate-100">{p.name}</div>
            <div className="text-xs text-slate-500 mb-3">
              {p.ioc ?? "—"} · {p.first_year}–{p.last_year} · {p.career_matches} matches
            </div>
            <div className="grid grid-cols-2 gap-x-4 gap-y-1.5 text-xs">
              <Stat label="Best EASS" value={best.eass.toFixed(1)} highlight />
              <Stat label={`Best season`} value={best.year} />
              <Stat label="Peak Elo" value={Math.round(p.peak_elo)} />
              <Stat label="Career best rank" value={p.career_best_rank ? `#${Math.round(p.career_best_rank)}` : "—"} />
              <Stat label="Career win %" value={pct(p.career_win_pct)} />
              <Stat label="Best-season win %" value={pct(best.win_pct)} />
              <Stat label="1st serve win %" value={pct(best.first_serve_win_pct)} />
              <Stat label="Return pts won %" value={pct(best.return_points_won_pct)} />
            </div>
          </div>
        );
      })}
    </div>
  );
}

function Stat({ label, value, highlight }) {
  return (
    <div>
      <div className="text-slate-500">{label}</div>
      <div className={highlight ? "font-mono text-sky-300" : "font-mono text-slate-200"}>{value}</div>
    </div>
  );
}
