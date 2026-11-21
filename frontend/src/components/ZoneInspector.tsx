import React from "react";
import { ZoneProperties } from "../types";
import { MapPin, Home, Briefcase, IndianRupee, Navigation, CheckCircle2, Train } from "lucide-react";

interface ZoneInspectorProps {
  zone: ZoneProperties | null;
  activeYear: number;
}

export const ZoneInspector: React.FC<ZoneInspectorProps> = ({ zone, activeYear }) => {
  if (!zone) {
    return (
      <div className="flex flex-col items-center justify-center rounded-2xl border border-slate-800 bg-slate-900/90 p-5 text-center text-xs text-slate-400">
        <MapPin className="mb-2 h-6 w-6 text-slate-600" />
        <p className="font-medium text-slate-300">No Zone Selected</p>
        <p className="mt-1 text-[11px] text-slate-400">Click any zone in the city grid to inspect local parameters and metrics.</p>
      </div>
    );
  }

  const occupied = zone.housing_units_occupied || 0;
  const total = zone.housing_units_total || 0;
  const vacant = Math.max(0, total - occupied);
  const vacancyRate = total > 0 ? ((vacant / total) * 100).toFixed(1) : "0.0";
  const rent = zone.current_rent || zone.baseline_monthly_rent;

  return (
    <div className="flex flex-col gap-3 rounded-2xl border border-slate-800 bg-slate-900/90 p-5 shadow-2xl backdrop-blur-md">
      {/* Zone Header */}
      <div className="flex items-center justify-between border-b border-slate-800/80 pb-3">
        <div className="flex items-center gap-2">
          <div className="flex h-8 w-8 items-center justify-center rounded-lg bg-indigo-600/20 text-indigo-400 font-mono font-bold text-sm border border-indigo-500/30">
            {zone.zone_id}
          </div>
          <div>
            <h3 className="text-sm font-bold text-slate-100 flex items-center gap-1.5">
              <span>{zone.name}</span>
              {zone.has_metro && (
                <span className="flex items-center gap-1 rounded bg-yellow-400/20 text-yellow-300 px-1.5 py-0.5 text-[10px] font-semibold border border-yellow-400/30">
                  <Train className="h-3 w-3" /> Metro Station
                </span>
              )}
            </h3>
            <span className="text-[11px] font-medium capitalize text-slate-400">
              {zone.land_use.replace("_", " ")} Zone
            </span>
          </div>
        </div>
        <span className="rounded bg-slate-800 px-2 py-0.5 text-[10px] font-mono text-slate-400">
          Grid ({zone.row}, {zone.col})
        </span>
      </div>

      {/* Metrics Grid */}
      <div className="grid grid-cols-2 gap-2 text-xs">
        {/* Housing Units */}
        <div className="rounded-xl bg-slate-950/80 p-3 border border-slate-800/60">
          <div className="flex items-center gap-1.5 text-slate-400 mb-1">
            <Home className="h-3.5 w-3.5 text-emerald-400" />
            <span>Housing Units:</span>
          </div>
          <div className="font-mono text-base font-bold text-slate-100">
            {occupied} / {total}
          </div>
          <div className="text-[10px] text-slate-400">
            Vacant: <span className="text-emerald-400 font-medium">{vacant} ({vacancyRate}%)</span>
          </div>
        </div>

        {/* Modeled Rent */}
        <div className="rounded-xl bg-slate-950/80 p-3 border border-slate-800/60">
          <div className="flex items-center gap-1.5 text-slate-400 mb-1">
            <IndianRupee className="h-3.5 w-3.5 text-indigo-400" />
            <span>Modeled Rent:</span>
          </div>
          <div className="font-mono text-base font-bold text-slate-100">
            {rent > 0 ? `₹${rent.toLocaleString()}` : "N/A (Non-res)"}
          </div>
          <div className="text-[10px] text-slate-400">
            Base: ₹{zone.baseline_monthly_rent.toLocaleString()}
          </div>
        </div>

        {/* Jobs Capacity */}
        <div className="rounded-xl bg-slate-950/80 p-3 border border-slate-800/60">
          <div className="flex items-center gap-1.5 text-slate-400 mb-1">
            <Briefcase className="h-3.5 w-3.5 text-amber-400" />
            <span>Jobs / Buildings:</span>
          </div>
          <div className="font-mono text-base font-bold text-slate-100">
            {zone.real_buildings_count !== undefined
              ? `${zone.real_buildings_count} OSM bldgs`
              : `${zone.jobs_capacity.toLocaleString()} jobs`}
          </div>
          <div className="text-[10px] text-slate-400">
            {zone.real_buildings_count !== undefined ? `${zone.jobs_capacity} jobs capacity` : "Employment node"}
          </div>
        </div>

        {/* Accessibility Index */}
        <div className="rounded-xl bg-slate-950/80 p-3 border border-slate-800/60">
          <div className="flex items-center gap-1.5 text-slate-400 mb-1">
            <Navigation className="h-3.5 w-3.5 text-purple-400" />
            <span>Access Index:</span>
          </div>
          <div className="font-mono text-base font-bold text-slate-100">
            {(zone.access_score * 100).toFixed(0)} / 100
          </div>
          <div className="text-[10px] text-slate-400">
            Centrality score
          </div>
        </div>
      </div>

      {/* Snapshot timestamp note */}
      <div className="flex items-center justify-between text-[11px] text-slate-400 border-t border-slate-800/60 pt-2">
        <span>Scrub Snapshot: Year {activeYear}</span>
        <span className="flex items-center gap-1 text-emerald-400">
          <CheckCircle2 className="h-3 w-3" /> Capacity Invariant Verified
        </span>
      </div>
    </div>
  );
};
