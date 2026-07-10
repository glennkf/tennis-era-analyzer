import { useState } from "react";

export default function MethodologyPanel({ meta }) {
  const [open, setOpen] = useState(false);
  if (!meta) return null;

  return (
    <div className="rounded-xl border border-era-border bg-era-panel">
      <button
        onClick={() => setOpen((o) => !o)}
        className="w-full flex items-center justify-between px-5 py-3 text-sm font-semibold uppercase tracking-wide text-slate-300"
      >
        Methodology
        <span className="text-slate-500 text-xs">{open ? "Hide ▲" : "Show ▼"}</span>
      </button>
      {open && (
        <div className="px-5 pb-5 space-y-3 text-xs text-slate-400 leading-relaxed">
          {Object.entries(meta.methodology).map(([key, text]) => (
            <div key={key}>
              <div className="text-slate-300 font-medium mb-0.5">
                {key.replace(/_/g, " ")}
              </div>
              <p>{text}</p>
            </div>
          ))}
          <p className="pt-2 border-t border-era-border text-slate-500">
            Generated {new Date(meta.generated_at).toLocaleString()} · {meta.player_count.toLocaleString()}{" "}
            players · {meta.player_season_count.toLocaleString()} player-seasons · {meta.year_range[0]}–
            {meta.year_range[1]}
          </p>
        </div>
      )}
    </div>
  );
}
