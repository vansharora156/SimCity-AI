import React from "react";
import { X, Download, ShieldAlert, FileText, CheckCircle, Database } from "lucide-react";
import { RunResults } from "../types";

interface AssumptionsModalProps {
  isOpen: boolean;
  onClose: () => void;
  runResults: RunResults | null;
}

export const AssumptionsModal: React.FC<AssumptionsModalProps> = ({
  isOpen,
  onClose,
  runResults,
}) => {
  if (!isOpen) return null;

  const downloadCSV = () => {
    if (!runResults) return;
    const rows = [
      ["year", "metric", "unit", "baseline", "policy", "delta"],
    ];

    runResults.years.forEach((yr) => {
      const y = yr.year;
      Object.keys(yr.baseline).forEach((m) => {
        if (m === "year") return;
        const b = (yr.baseline as any)[m];
        const p = (yr.policy as any)[m];
        const d = (yr.delta as any)[m];
        const unit = runResults.units[m] || "";
        rows.push([y.toString(), m, unit, b?.toString() || "", p?.toString() || "", d?.toString() || ""]);
      });
    });

    const csvContent = "data:text/csv;charset=utf-8," + rows.map((e) => e.join(",")).join("\n");
    const encodedUri = encodeURI(csvContent);
    const link = document.createElement("a");
    link.setAttribute("href", encodedUri);
    link.setAttribute("download", `simcity_ai_run_${runResults.job_id}.csv`);
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
  };

  const downloadJSON = () => {
    if (!runResults) return;
    const dataStr = "data:text/json;charset=utf-8," + encodeURIComponent(JSON.stringify(runResults, null, 2));
    const downloadAnchor = document.createElement("a");
    downloadAnchor.setAttribute("href", dataStr);
    downloadAnchor.setAttribute("download", `simcity_ai_results_${runResults.job_id}.json`);
    document.body.appendChild(downloadAnchor);
    downloadAnchor.click();
    downloadAnchor.remove();
  };

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/80 p-4 backdrop-blur-sm animate-in fade-in duration-200">
      <div className="relative flex max-h-[85vh] w-full max-w-2xl flex-col rounded-2xl border border-slate-700 bg-slate-900 p-6 shadow-2xl">
        {/* Header */}
        <div className="flex items-center justify-between border-b border-slate-800 pb-4">
          <div className="flex items-center gap-2.5">
            <ShieldAlert className="h-5 w-5 text-indigo-400" />
            <h2 className="text-lg font-bold text-slate-100">
              Model Assumptions, Limitations & Provenance
            </h2>
          </div>
          <button
            onClick={onClose}
            className="rounded-lg p-1.5 text-slate-400 hover:bg-slate-800 hover:text-slate-200"
          >
            <X className="h-5 w-5" />
          </button>
        </div>

        {/* Scrollable Content */}
        <div className="flex flex-col gap-4 overflow-y-auto py-4 text-xs text-slate-300 pr-1">
          {/* Epistemic Alert */}
          <div className="rounded-xl border border-amber-500/30 bg-amber-500/10 p-3.5 text-amber-200">
            <h4 className="font-bold flex items-center gap-1.5 text-amber-300 mb-1">
              <ShieldAlert className="h-4 w-4" /> Epistemic & Ethical Guardrails
            </h4>
            <p className="leading-relaxed text-[11px]">
              This simulator is an <strong>illustrative urban scenario exploration tool</strong>, not an empirical forecasting model or legal zoning authority. It does NOT forecast actual property valuations or actual resident displacement. Agents are synthetic abstractions.
            </p>
          </div>

          {/* Model Specification & Mechanics */}
          <div className="space-y-2 rounded-xl bg-slate-950 p-4 border border-slate-800">
            <h3 className="text-sm font-semibold text-slate-200 flex items-center gap-2">
              <FileText className="h-4 w-4 text-purple-400" /> Mathematical Specifications & Behavior Rules
            </h3>
            <ul className="list-disc pl-5 space-y-1.5 text-[11px] text-slate-400">
              <li>
                <strong className="text-slate-200">Closed-Population Accounting:</strong> Total household count and population are conserved across all 11 snapshots (Year 0..10).
              </li>
              <li>
                <strong className="text-slate-200">Housing Scarcity Feedback:</strong> Modeled rents respond to occupancy pressure:{" "}
                <code className="text-purple-300">scarcity = clamp((demand - vacant) / total, -1, 1)</code> and{" "}
                <code className="text-purple-300">rent(t+1) = clamp(rent(t) * (1 + α * scarcity), floor, ceiling)</code>.
              </li>
              <li>
                <strong className="text-slate-200">Pre-Policy Invariance:</strong> Policies respect explicit construction lag periods. Before completion, paired delta between baseline and policy is strictly zero.
              </li>
              <li>
                <strong className="text-slate-200">Supply Invariant:</strong> Zone occupancy never exceeds physical modeled housing capacity (<code className="text-emerald-300">occupied ≤ total</code>).
              </li>
            </ul>
          </div>

          {/* Provenance & Open Standards */}
          <div className="space-y-2 rounded-xl bg-slate-950 p-4 border border-slate-800">
            <h3 className="text-sm font-semibold text-slate-200 flex items-center gap-2">
              <Database className="h-4 w-4 text-emerald-400" /> Geospatial Provenance
            </h3>
            <p className="text-[11px] text-slate-400">
              The default study area is a 6×6 synthetic city (36 zones) in WGS84 (<code className="text-indigo-300">EPSG:4326</code>). Spatial areas are computed using projected metric CRS (<code className="text-indigo-300">EPSG:3857</code>).
            </p>
          </div>
        </div>

        {/* Footer with Data Export Buttons */}
        <div className="flex flex-wrap items-center justify-between gap-3 border-t border-slate-800 pt-4">
          <div className="text-[11px] text-slate-400">
            Export run manifests & verified CSV time series.
          </div>

          <div className="flex items-center gap-2">
            <button
              onClick={downloadJSON}
              disabled={!runResults}
              className="flex items-center gap-1.5 rounded-lg bg-slate-800 px-3 py-1.5 text-xs font-semibold text-slate-200 hover:bg-slate-700 disabled:opacity-40 transition"
            >
              <Download className="h-3.5 w-3.5" /> Export JSON
            </button>
            <button
              onClick={downloadCSV}
              disabled={!runResults}
              className="flex items-center gap-1.5 rounded-lg bg-indigo-600 px-3.5 py-1.5 text-xs font-semibold text-white hover:bg-indigo-500 disabled:opacity-40 transition shadow"
            >
              <Download className="h-3.5 w-3.5" /> Download CSV Bundle
            </button>
          </div>
        </div>
      </div>
    </div>
  );
};
