import React from "react";
import { LandUse, PolicyChange } from "../types";
import { Sliders, Play, PlusCircle, Trash2, Train, RefreshCw } from "lucide-react";

interface PolicyPanelProps {
  policy: PolicyChange;
  onPolicyChange: (policy: PolicyChange) => void;
  affectedZoneIds: string[];
  onSelectPresetZones: (presetName: string) => void;
  onClearAffectedZones: () => void;
  onRunSimulation: () => void;
  isRunning: boolean;
  progressPct: number;
  agentCount: number;
  onAgentCountChange: (count: number) => void;
  seed: number;
  onSeedChange: (seed: number) => void;
}

export const PolicyPanel: React.FC<PolicyPanelProps> = ({
  policy,
  onPolicyChange,
  affectedZoneIds,
  onSelectPresetZones,
  onClearAffectedZones,
  onRunSimulation,
  isRunning,
  progressPct,
  agentCount,
  onAgentCountChange,
  seed,
  onSeedChange,
}) => {
  const additionalUnitsPerZone = policy.attributes.additional_housing_units || 150;
  const totalNewCapacity = affectedZoneIds.length * additionalUnitsPerZone;

  return (
    <div className="flex flex-col gap-4 rounded-2xl border border-slate-800 bg-slate-900/90 p-5 shadow-2xl backdrop-blur-md">
      {/* Header */}
      <div className="flex items-center justify-between border-b border-slate-800/80 pb-3">
        <div className="flex items-center gap-2">
          <Sliders className="h-5 w-5 text-purple-400" />
          <h2 className="text-base font-semibold text-slate-100">Policy Intervention</h2>
        </div>
        <span className="rounded-full bg-purple-500/10 px-2.5 py-0.5 text-xs font-semibold text-purple-400 border border-purple-500/20">
          Counterfactual Engine
        </span>
      </div>

      {/* Target Zones Selection */}
      <div className="flex flex-col gap-2">
        <div className="flex items-center justify-between text-xs">
          <span className="font-medium text-slate-300">
            Target Zones ({affectedZoneIds.length} selected):
          </span>
          {affectedZoneIds.length > 0 && (
            <button
              onClick={onClearAffectedZones}
              className="flex items-center gap-1 text-slate-400 hover:text-red-400"
            >
              <Trash2 className="h-3 w-3" /> Clear
            </button>
          )}
        </div>

        {affectedZoneIds.length > 0 ? (
          <div className="flex flex-wrap gap-1.5 max-h-20 overflow-y-auto p-1 rounded-lg bg-slate-950 border border-slate-800">
            {affectedZoneIds.map((zid) => (
              <span
                key={zid}
                className="rounded bg-purple-950/80 px-2 py-0.5 font-mono text-xs font-semibold text-purple-300 border border-purple-700/50"
              >
                {zid}
              </span>
            ))}
          </div>
        ) : (
          <div className="rounded-lg border border-dashed border-slate-700 bg-slate-950/60 p-2.5 text-center text-xs text-slate-400">
            No zones selected. Use presets below or <span className="text-purple-400">Shift+Click</span> map cells.
          </div>
        )}

        {/* Quick Presets */}
        <div className="flex flex-wrap gap-1.5 pt-1 text-xs">
          <span className="text-slate-400 text-[11px] self-center">Presets:</span>
          <button
            onClick={() => onSelectPresetZones("fringe_mixed")}
            className="rounded bg-slate-800 px-2 py-1 text-slate-300 hover:bg-slate-700 transition"
          >
            Fringe Rings (Z13, Z14, Z19, Z20)
          </button>
          <button
            onClick={() => onSelectPresetZones("east_corridor")}
            className="rounded bg-slate-800 px-2 py-1 text-slate-300 hover:bg-slate-700 transition"
          >
            East Transit Axis
          </button>
        </div>
      </div>

      {/* Policy Type & New Land Use */}
      <div className="grid grid-cols-2 gap-3">
        <div className="flex flex-col gap-1.5">
          <label className="text-xs font-medium text-slate-300">New Land Use</label>
          <select
            value={policy.attributes.new_land_use || "residential"}
            onChange={(e) =>
              onPolicyChange({
                ...policy,
                attributes: {
                  ...policy.attributes,
                  new_land_use: e.target.value as LandUse,
                },
              })
            }
            className="rounded-lg border border-slate-700 bg-slate-800 px-2.5 py-1.5 text-xs text-slate-200 focus:border-purple-500 focus:outline-none"
          >
            <option value="residential">Residential (High Density)</option>
            <option value="mixed_use">Mixed Use (Housing + Retail)</option>
            <option value="commercial">Commercial Hub</option>
          </select>
        </div>

        <div className="flex flex-col gap-1.5">
          <label className="text-xs font-medium text-slate-300">Add Units/Zone</label>
          <input
            type="number"
            min={0}
            max={500}
            step={25}
            value={additionalUnitsPerZone}
            onChange={(e) =>
              onPolicyChange({
                ...policy,
                attributes: {
                  ...policy.attributes,
                  additional_housing_units: parseInt(e.target.value) || 0,
                },
              })
            }
            className="rounded-lg border border-slate-700 bg-slate-800 px-2.5 py-1.5 text-xs font-mono text-slate-200 focus:border-purple-500 focus:outline-none"
          />
        </div>
      </div>

      {/* Timeline Constraints: Effective Year + Construction Lag */}
      <div className="grid grid-cols-2 gap-3 rounded-xl bg-slate-950/70 p-3 border border-slate-800/80">
        <div className="flex flex-col gap-1">
          <div className="flex justify-between text-xs">
            <span className="text-slate-400">Effective Year:</span>
            <span className="font-mono font-bold text-slate-200">Year {policy.effective_year}</span>
          </div>
          <input
            type="range"
            min={0}
            max={8}
            value={policy.effective_year}
            onChange={(e) =>
              onPolicyChange({
                ...policy,
                effective_year: parseInt(e.target.value),
              })
            }
            className="accent-purple-500 cursor-pointer"
          />
        </div>

        <div className="flex flex-col gap-1">
          <div className="flex justify-between text-xs">
            <span className="text-slate-400">Construction Lag:</span>
            <span className="font-mono font-bold text-slate-200">{policy.construction_lag_years} yr</span>
          </div>
          <input
            type="range"
            min={0}
            max={3}
            value={policy.construction_lag_years}
            onChange={(e) =>
              onPolicyChange({
                ...policy,
                construction_lag_years: parseInt(e.target.value),
              })
            }
            className="accent-purple-500 cursor-pointer"
          />
        </div>

        <div className="col-span-2 text-[11px] text-slate-400 border-t border-slate-800/60 pt-2">
          Opens at: <span className="font-semibold text-emerald-400">Year {policy.effective_year + policy.construction_lag_years}</span> · Pre-opening delta is mathematically invariant (0.00).
        </div>
      </div>

      {/* Capacity Impact Preview */}
      <div className="flex items-center justify-between rounded-xl bg-indigo-950/40 p-3 border border-indigo-800/40 text-xs">
        <div>
          <span className="text-indigo-300 font-medium">Estimated New Housing:</span>
          <div className="font-mono text-base font-bold text-indigo-100">
            +{totalNewCapacity.toLocaleString()} units
          </div>
        </div>
        <div className="text-right text-[11px] text-indigo-300/80">
          Across {affectedZoneIds.length} target zones
        </div>
      </div>

      {/* Simulation Run Settings */}
      <div className="flex items-center justify-between gap-3 pt-1">
        <div className="flex items-center gap-2">
          <span className="text-xs text-slate-400">Agents:</span>
          <select
            value={agentCount}
            onChange={(e) => onAgentCountChange(parseInt(e.target.value))}
            className="rounded border border-slate-700 bg-slate-800 px-2 py-1 text-xs text-slate-200"
          >
            <option value={300}>300 households</option>
            <option value={500}>500 households</option>
            <option value={1000}>1,000 households</option>
          </select>
        </div>

        <div className="flex items-center gap-1.5">
          <span className="text-xs text-slate-400">Seed:</span>
          <input
            type="number"
            value={seed}
            onChange={(e) => onSeedChange(parseInt(e.target.value) || 42)}
            className="w-16 rounded border border-slate-700 bg-slate-800 px-1.5 py-1 text-xs font-mono text-slate-200"
          />
        </div>
      </div>

      {/* Run Button */}
      <button
        onClick={onRunSimulation}
        disabled={isRunning}
        className={`mt-1 flex w-full items-center justify-center gap-2 rounded-xl py-3 text-sm font-semibold text-white shadow-lg transition-all ${
          isRunning
            ? "bg-slate-700 cursor-not-allowed text-slate-400"
            : "bg-gradient-to-r from-purple-600 to-indigo-600 hover:from-purple-500 hover:to-indigo-500 hover:shadow-indigo-500/25 active:scale-[0.99]"
        }`}
      >
        {isRunning ? (
          <>
            <RefreshCw className="h-4 w-4 animate-spin" />
            <span>Simulating 10 Years ({progressPct}%)...</span>
          </>
        ) : (
          <>
            <Play className="h-4 w-4 fill-white" />
            <span>Run Paired Counterfactual (Baseline vs Policy)</span>
          </>
        )}
      </button>
    </div>
  );
};
