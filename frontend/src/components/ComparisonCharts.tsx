import React, { useState } from "react";
import { PairedYearResult } from "../types";
import { LineChart as ChartIcon, Info } from "lucide-react";

interface ComparisonChartsProps {
  years: PairedYearResult[];
  activeYear: number;
  onSelectYear: (year: number) => void;
}

type ChartMetric = "rent" | "commute" | "burden" | "relocation";

export const ComparisonCharts: React.FC<ComparisonChartsProps> = ({
  years,
  activeYear,
  onSelectYear,
}) => {
  const [selectedMetric, setSelectedMetric] = useState<ChartMetric>("rent");

  if (!years || years.length === 0) {
    return (
      <div className="flex h-64 items-center justify-center rounded-2xl border border-slate-800 bg-slate-900/90 text-slate-400">
        Run simulation to view 10-year trajectory comparison charts.
      </div>
    );
  }

  // Extract series
  let baselineValues: number[] = [];
  let policyValues: number[] = [];
  let unit = "";
  let metricLabel = "";

  if (selectedMetric === "rent") {
    metricLabel = "Median Modeled Rent";
    unit = "INR/mo";
    baselineValues = years.map((y) => y.baseline.median_modeled_rent);
    policyValues = years.map((y) => y.policy.median_modeled_rent);
  } else if (selectedMetric === "commute") {
    metricLabel = "Mean Commute Time";
    unit = "min";
    baselineValues = years.map((y) => y.baseline.mean_commute_min);
    policyValues = years.map((y) => y.policy.mean_commute_min);
  } else if (selectedMetric === "burden") {
    metricLabel = "Cost-Burdened Share";
    unit = "%";
    baselineValues = years.map((y) => y.baseline.cost_burdened_share_pct);
    policyValues = years.map((y) => y.policy.cost_burdened_share_pct);
  } else {
    metricLabel = "Relocation Rate";
    unit = "%/yr";
    baselineValues = years.map((y) => y.baseline.relocation_rate_pct);
    policyValues = years.map((y) => y.policy.relocation_rate_pct);
  }

  const allVals = [...baselineValues, ...policyValues];
  const minVal = Math.min(...allVals) * 0.96;
  const maxVal = Math.max(...allVals) * 1.04;
  const range = maxVal - minVal || 1;

  // Chart coordinates SVG
  const width = 600;
  const height = 200;
  const padLeft = 60;
  const padRight = 20;
  const padTop = 20;
  const padBottom = 30;

  const getX = (idx: number) => padLeft + (idx / 10) * (width - padLeft - padRight);
  const getY = (val: number) => height - padBottom - ((val - minVal) / range) * (height - padTop - padBottom);

  const baselinePoints = baselineValues.map((v, i) => `${getX(i)},${getY(v)}`).join(" ");
  const policyPoints = policyValues.map((v, i) => `${getX(i)},${getY(v)}`).join(" ");

  return (
    <div className="flex flex-col gap-3 rounded-2xl border border-slate-800 bg-slate-900/90 p-5 shadow-2xl backdrop-blur-md">
      {/* Chart Top Header & Metric Tabs */}
      <div className="flex flex-wrap items-center justify-between gap-3 border-b border-slate-800/80 pb-3">
        <div className="flex items-center gap-2">
          <ChartIcon className="h-5 w-5 text-indigo-400" />
          <h3 className="text-sm font-semibold text-slate-100">10-Year Paired Counterfactual Trajectory</h3>
        </div>

        <div className="flex items-center gap-1 rounded-lg bg-slate-800/80 p-1 text-xs">
          {(
            [
              { id: "rent", label: "Rent" },
              { id: "burden", label: "Affordability" },
              { id: "commute", label: "Commute" },
              { id: "relocation", label: "Mobility" },
            ] as const
          ).map((tab) => (
            <button
              key={tab.id}
              onClick={() => setSelectedMetric(tab.id)}
              className={`rounded-md px-2.5 py-1 font-medium transition ${
                selectedMetric === tab.id
                  ? "bg-indigo-600 text-white shadow-sm"
                  : "text-slate-300 hover:bg-slate-700/60"
              }`}
            >
              {tab.label}
            </button>
          ))}
        </div>
      </div>

      {/* SVG Line Chart */}
      <div className="relative w-full overflow-hidden rounded-xl bg-slate-950 p-2 border border-slate-800/60">
        <svg viewBox={`0 0 ${width} ${height}`} className="w-full h-48 select-none">
          {/* Grid lines */}
          {[0, 0.25, 0.5, 0.75, 1].map((pct, i) => {
            const y = height - padBottom - pct * (height - padTop - padBottom);
            const val = minVal + pct * range;
            return (
              <g key={i}>
                <line
                  x1={padLeft}
                  y1={y}
                  x2={width - padRight}
                  y2={y}
                  stroke="#1e293b"
                  strokeDasharray="3 3"
                />
                <text
                  x={padLeft - 8}
                  y={y + 4}
                  textAnchor="end"
                  className="fill-slate-400 font-mono text-[10px]"
                >
                  {selectedMetric === "rent"
                    ? `₹${Math.round(val / 1000)}k`
                    : `${val.toFixed(1)}`}
                </text>
              </g>
            );
          })}

          {/* Active year vertical scrubber line */}
          <line
            x1={getX(activeYear)}
            y1={padTop}
            x2={getX(activeYear)}
            y2={height - padBottom}
            stroke="#6366f1"
            strokeWidth="1.5"
            strokeDasharray="4 2"
          />

          {/* Baseline Curve (Dashed Slate) */}
          <polyline
            fill="none"
            stroke="#94a3b8"
            strokeWidth="2.5"
            strokeDasharray="4 3"
            points={baselinePoints}
          />

          {/* Policy Curve (Solid Emerald/Purple) */}
          <polyline
            fill="none"
            stroke="#10b981"
            strokeWidth="3"
            points={policyPoints}
          />

          {/* Data Points */}
          {years.map((y, i) => {
            const x = getX(i);
            const yBase = getY(baselineValues[i]);
            const yPol = getY(policyValues[i]);
            const isCur = i === activeYear;

            return (
              <g key={i} className="cursor-pointer" onClick={() => onSelectYear(i)}>
                {/* Year X-axis label */}
                <text
                  x={x}
                  y={height - padBottom + 16}
                  textAnchor="middle"
                  className={`font-mono text-[10px] ${
                    isCur ? "fill-indigo-400 font-bold" : "fill-slate-400"
                  }`}
                >
                  Y{i}
                </text>

                {/* Baseline point */}
                <circle cx={x} cy={yBase} r={isCur ? 4.5 : 2.5} fill="#94a3b8" />

                {/* Policy point */}
                <circle
                  cx={x}
                  cy={yPol}
                  r={isCur ? 6 : 3.5}
                  fill="#10b981"
                  stroke={isCur ? "#ffffff" : "none"}
                  strokeWidth="1.5"
                />
              </g>
            );
          })}
        </svg>

        {/* Legend */}
        <div className="flex items-center justify-between px-4 py-2 border-t border-slate-900 text-xs">
          <div className="flex items-center gap-4">
            <div className="flex items-center gap-1.5">
              <span className="inline-block w-4 h-0.5 border-t-2 border-dashed border-slate-400"></span>
              <span className="text-slate-400">Baseline (Constrained)</span>
            </div>
            <div className="flex items-center gap-1.5">
              <span className="inline-block w-4 h-1 rounded bg-emerald-500"></span>
              <span className="font-semibold text-emerald-400">Policy Intervention</span>
            </div>
          </div>

          <div className="text-[11px] font-mono text-slate-400">
            Year {activeYear}: Baseline = {baselineValues[activeYear]} {unit} · Policy ={" "}
            {policyValues[activeYear]} {unit} (Δ ={" "}
            {(policyValues[activeYear] - baselineValues[activeYear]).toFixed(1)})
          </div>
        </div>
      </div>
    </div>
  );
};
