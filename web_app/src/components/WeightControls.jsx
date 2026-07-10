import { WEIGHT_KEYS, WEIGHT_LABELS, normalizeWeights } from "../lib/scoring.js";

export default function WeightControls({ weights, onChange }) {
  const normalized = normalizeWeights(weights);

  function handleSlider(key, value) {
    onChange({ ...weights, [key]: Number(value) });
  }

  function reset() {
    onChange({ peakElo: 35, seasonElo: 30, depthIndex: 20, volumeConfidence: 15 });
  }

  return (
    <div className="rounded-xl border border-era-border bg-era-panel p-5">
      <div className="flex items-center justify-between mb-4">
        <h2 className="text-sm font-semibold uppercase tracking-wide text-slate-300">
          Era-Adjusted Strength Score — Weights
        </h2>
        <button
          onClick={reset}
          className="text-xs text-slate-400 hover:text-sky-400 transition-colors"
        >
          Reset defaults
        </button>
      </div>
      <div className="grid grid-cols-1 sm:grid-cols-2 gap-x-8 gap-y-4">
        {WEIGHT_KEYS.map((key) => (
          <div key={key}>
            <div className="flex justify-between text-xs mb-1">
              <span className="text-slate-300">{WEIGHT_LABELS[key]}</span>
              <span className="text-sky-400 font-mono">{Math.round(normalized[key] * 100)}%</span>
            </div>
            <input
              type="range"
              min={0}
              max={100}
              value={weights[key]}
              onChange={(e) => handleSlider(key, e.target.value)}
              className="w-full accent-sky-500"
            />
          </div>
        ))}
      </div>
      <p className="mt-4 text-xs text-slate-500 leading-relaxed">
        Sliders are relative weights (auto-normalized to 100%). All four components are
        precomputed 0-100 scores from the Python data engine; moving a slider only changes
        how they're blended, live, in your browser.
      </p>
    </div>
  );
}
