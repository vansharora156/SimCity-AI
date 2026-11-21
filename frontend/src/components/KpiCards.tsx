import React from "react";
import { PairedYearResult } from "../types";
import { TrendingDown, TrendingUp, Minus, Users, DollarSign, Clock, ShieldAlert } from "lucide-react";

interface KpiCardsProps {
  currentYearResult: PairedYearResult | null;
  activeYear: number;
}

export const KpiCards: React.FC<KpiCardsProps> = ({ currentYearResult, activeYear }) => {
  if (!currentYearResult) {
    return (
      <div className="grid grid-cols-2 lg:grid-cols-4 gap-3">
        {[1, 2, 3, 4].map((i) => (
          <div key={i} className="h-28 rounded-xl bg-slate-900/60 border border-slate-800 animate-pulse" />
        ))}
      </div>
    );
  }

  const { baseline, policy, delta } = currentYearResult;

  const kpis = [
    {
      id: "population",
      label: "Total Modeled Population",
      unit: "persons",
      icon: Users,
      baselineVal: baseline.total_population.toLocaleString(),
      policyVal: policy.total_population.toLocaleString(),
      deltaVal: delta.total_population,
      deltaFormatted: delta.total_population === 0 ? "0 (Closed)" : (delta.total_population > 0 ? `+${delta.total_population}` : `${delta.total_population}`),
      isGood: delta.total_population >= 0,
      isNeutral: delta.total_population === 0,
    },
    {
      id: "rent",
      label: "Median Modeled Rent",
      unit: "INR/mo",
      icon: DollarSign,
      baselineVal: `₹${baseline.median_modeled_rent.toLocaleString()}`,
      policyVal: `₹${policy.median_modeled_rent.toLocaleString()}`,
      deltaVal: delta.median_modeled_rent,
      deltaFormatted: delta.median_modeled_rent === 0 ? "₹0" : (delta.median_modeled_rent < 0 ? `-₹${Math.abs(delta.median_modeled_rent)}` : `+₹${delta.median_modeled_rent}`),
      // Lower rent or stable rent is good for affordability
      isGood: delta.median_modeled_rent <= 0,
      isNeutral: delta.median_modeled_rent === 0,
    },
    {
      id: "commute",
      label: "Mean Commute Time",
      unit: "minutes",
      icon: Clock,
      baselineVal: `${baseline.mean_commute_min} min`,
      policyVal: `${policy.mean_commute_min} min`,
      deltaVal: delta.mean_commute_min,
      deltaFormatted: delta.mean_commute_min === 0 ? "0.0 min" : (delta.mean_commute_min < 0 ? `${delta.mean_commute_min} min` : `+${delta.mean_commute_min} min`),
      isGood: delta.mean_commute_min <= 0,
      isNeutral: delta.mean_commute_min === 0,
    },
    {
      id: "burden",
      label: "Cost-Burdened Share (>30%)",
      unit: "% households",
      icon: ShieldAlert,
      baselineVal: `${baseline.cost_burdened_share_pct}%`,
      policyVal: `${policy.cost_burdened_share_pct}%`,
      deltaVal: delta.cost_burdened_share_pct,
      deltaFormatted: delta.cost_burdened_share_pct === 0 ? "0.0%" : (delta.cost_burdened_share_pct < 0 ? `${delta.cost_burdened_share_pct}%` : `+${delta.cost_burdened_share_pct}%`),
      isGood: delta.cost_burdened_share_pct <= 0,
      isNeutral: delta.cost_burdened_share_pct === 0,
    },
  ];

  return (
    <div className="grid grid-cols-2 lg:grid-cols-4 gap-3.5">
      {kpis.map((kpi) => {
        const Icon = kpi.icon;
        return (
          <div
            key={kpi.id}
            className="flex flex-col justify-between rounded-2xl border border-slate-800 bg-slate-900/90 p-4 shadow-xl backdrop-blur-md transition hover:border-slate-700/80"
          >
            {/* Top row: Label & Icon */}
            <div className="flex items-center justify-between text-slate-400">
              <span className="text-xs font-semibold tracking-wide uppercase">{kpi.label}</span>
              <Icon className="h-4 w-4 text-indigo-400" />
            </div>

            {/* Middle: Policy value */}
            <div className="my-2">
              <div className="font-mono text-xl font-extrabold text-slate-100">
                {kpi.policyVal}
              </div>
              <div className="text-[11px] text-slate-400">
                Baseline: <span className="font-mono text-slate-300">{kpi.baselineVal}</span>
              </div>
            </div>

            {/* Bottom: Delta badge */}
            <div className="flex items-center justify-between border-t border-slate-800/80 pt-2 text-xs">
              <span className="text-[11px] text-slate-400">Policy Δ:</span>
              <div
                className={`flex items-center gap-1 rounded-md px-2 py-0.5 font-mono text-xs font-bold ${
                  kpi.isNeutral
                    ? "bg-slate-800 text-slate-300"
                    : kpi.isGood
                    ? "bg-emerald-500/10 text-emerald-400 border border-emerald-500/20"
                    : "bg-rose-500/10 text-rose-400 border border-rose-500/20"
                }`}
              >
                {kpi.isNeutral ? (
                  <Minus className="h-3 w-3" />
                ) : kpi.isGood ? (
                  <TrendingDown className="h-3 w-3" />
                ) : (
                  <TrendingUp className="h-3 w-3" />
                )}
                <span>{kpi.deltaFormatted}</span>
              </div>
            </div>
          </div>
        );
      })}
    </div>
  );
};
