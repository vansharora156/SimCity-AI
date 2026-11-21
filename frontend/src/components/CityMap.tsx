import React, { useState } from "react";
import { FeatureCollection, LandUse, PolicyChange, ZoneFeature, ZoneProperties } from "../types";
import { Building2, Home, Landmark, Trees, Factory, Eye, Layers, Train } from "lucide-react";

interface CityMapProps {
  zones: FeatureCollection | null;
  selectedZone: ZoneProperties | null;
  onSelectZone: (zone: ZoneProperties) => void;
  affectedZoneIds: string[];
  onToggleZoneInPolicy: (zoneId: string) => void;
  activeYear: number;
  policyActive: boolean;
  zoneYearMetrics: Record<string, ZoneProperties> | null;
  colorMetric: "land_use" | "rent" | "population" | "vacancy";
  onColorMetricChange: (metric: "land_use" | "rent" | "population" | "vacancy") => void;
}

const LAND_USE_COLORS: Record<LandUse, string> = {
  residential: "#10b981", // Emerald
  commercial: "#3b82f6",  // Blue
  mixed_use: "#8b5cf6",   // Purple
  industrial: "#f59e0b",  // Amber
  park: "#059669",        // Dark green
};

export const CityMap: React.FC<CityMapProps> = ({
  zones,
  selectedZone,
  onSelectZone,
  affectedZoneIds,
  onToggleZoneInPolicy,
  activeYear,
  zoneYearMetrics,
  colorMetric,
  onColorMetricChange,
}) => {
  const [hoveredZone, setHoveredZone] = useState<ZoneProperties | null>(null);

  if (!zones || !zones.features) {
    return (
      <div className="flex h-96 items-center justify-center rounded-xl border border-slate-700 bg-slate-900/50 text-slate-400">
        Loading spatial grid...
      </div>
    );
  }

  // Calculate dynamic colors based on metric mode
  const getCellFillColor = (zp: ZoneProperties): string => {
    const dynamicZ = zoneYearMetrics?.[zp.zone_id] || zp;

    if (colorMetric === "land_use") {
      return LAND_USE_COLORS[dynamicZ.land_use] || "#64748b";
    }

    if (colorMetric === "rent") {
      const rent = dynamicZ.current_rent || dynamicZ.baseline_monthly_rent;
      if (rent === 0) return "#1e293b";
      // Interpolate from cyan/green (10,000) to red/purple (30,000)
      const ratio = Math.min(1, Math.max(0, (rent - 12000) / 18000));
      return `rgb(${Math.round(40 + ratio * 200)}, ${Math.round(180 - ratio * 120)}, ${Math.round(180 - ratio * 100)})`;
    }

    if (colorMetric === "population") {
      const pop = dynamicZ.population || dynamicZ.housing_units_occupied * 2.8;
      const ratio = Math.min(1, pop / 700);
      return `rgba(59, 130, 246, ${0.2 + ratio * 0.8})`;
    }

    if (colorMetric === "vacancy") {
      const total = dynamicZ.housing_units_total;
      const occ = dynamicZ.housing_units_occupied;
      const vacRate = total > 0 ? (total - occ) / total : 0;
      return `rgba(234, 179, 8, ${0.2 + vacRate * 0.8})`;
    }

    return "#334155";
  };

  return (
    <div className="relative flex flex-col rounded-2xl border border-slate-800 bg-slate-900/90 p-5 shadow-2xl backdrop-blur-md">
      {/* Top Controls Bar */}
      <div className="mb-4 flex flex-wrap items-center justify-between gap-3 border-b border-slate-800/80 pb-3">
        <div className="flex items-center gap-2">
          <Layers className="h-5 w-5 text-indigo-400" />
          <h2 className="text-base font-semibold text-slate-100">
            {zones.metadata?.label || "City Zoning Grid"}
          </h2>
          <span className="rounded-full bg-emerald-500/10 px-2 py-0.5 text-xs font-medium text-emerald-400 border border-emerald-500/20">
            {zones.metadata?.dataset_id === "real-delhi-cp-v1" ? "Real OpenStreetMap Data" : "Synthetic Grid"}
          </span>
        </div>

        {/* Color Metric Selector */}
        <div className="flex items-center gap-1.5 rounded-lg bg-slate-800/80 p-1 text-xs">
          <span className="px-2 font-medium text-slate-400">Color by:</span>
          {(
            [
              { id: "land_use", label: "Land Use" },
              { id: "rent", label: "Modeled Rent" },
              { id: "population", label: "Population" },
              { id: "vacancy", label: "Vacancy" },
            ] as const
          ).map((opt) => (
            <button
              key={opt.id}
              onClick={() => onColorMetricChange(opt.id)}
              className={`rounded-md px-2.5 py-1 font-medium transition-all ${
                colorMetric === opt.id
                  ? "bg-indigo-600 text-white shadow-sm"
                  : "text-slate-300 hover:bg-slate-700/60"
              }`}
            >
              {opt.label}
            </button>
          ))}
        </div>
      </div>

      {/* Grid Canvas Viewport */}
      <div className="relative flex items-center justify-center overflow-hidden rounded-xl bg-slate-950 p-4 border border-slate-800/50">
        <div className={`grid ${zones.features.length <= 25 ? "grid-cols-5" : "grid-cols-6"} gap-2.5 p-2 w-full max-w-[620px]`}>
          {zones.features.map((f) => {
            const zp = f.properties;
            const dynamicZ = zoneYearMetrics?.[zp.zone_id] || zp;
            const isSelected = selectedZone?.zone_id === zp.zone_id;
            const isAffectedByPolicy = affectedZoneIds.includes(zp.zone_id);
            const fillBg = getCellFillColor(zp);

            return (
              <div
                key={zp.zone_id}
                onClick={(e) => {
                  if (e.shiftKey) {
                    onToggleZoneInPolicy(zp.zone_id);
                  } else {
                    onSelectZone(dynamicZ);
                  }
                }}
                onMouseEnter={() => setHoveredZone(dynamicZ)}
                onMouseLeave={() => setHoveredZone(null)}
                className={`group relative flex flex-col justify-between aspect-square cursor-pointer rounded-xl p-2.5 transition-all duration-200 select-none ${
                  isSelected
                    ? "ring-2 ring-white scale-[1.03] shadow-lg shadow-indigo-500/20 z-10"
                    : "hover:scale-[1.02] hover:shadow-md"
                } ${
                  isAffectedByPolicy
                    ? "outline outline-2 outline-offset-2 outline-purple-400 animate-pulse"
                    : ""
                }`}
                style={{
                  backgroundColor: fillBg,
                  border: isSelected ? "2px solid #ffffff" : "1px solid rgba(255,255,255,0.15)",
                }}
              >
                {/* Zone ID, Metro Icon and Land Use Icon */}
                <div className="flex items-center justify-between text-white drop-shadow">
                  <div className="flex items-center gap-1">
                    <span className="font-mono text-xs font-bold tracking-tight">
                      {zp.zone_id}
                    </span>
                    {dynamicZ.has_metro && (
                      <span title="Delhi Metro Subway Station" className="rounded bg-yellow-400/90 text-slate-950 p-0.5">
                        <Train className="h-2.5 w-2.5" />
                      </span>
                    )}
                  </div>
                  {zp.land_use === "residential" && <Home className="h-3.5 w-3.5 opacity-90" />}
                  {zp.land_use === "commercial" && <Building2 className="h-3.5 w-3.5 opacity-90" />}
                  {zp.land_use === "mixed_use" && <Landmark className="h-3.5 w-3.5 opacity-90" />}
                  {zp.land_use === "industrial" && <Factory className="h-3.5 w-3.5 opacity-90" />}
                  {zp.land_use === "park" && <Trees className="h-3.5 w-3.5 opacity-90" />}
                </div>

                {/* Metric Readout in Cell */}
                <div className="mt-auto text-left text-white drop-shadow">
                  {colorMetric === "rent" ? (
                    <div className="text-[11px] font-semibold leading-tight">
                      ₹{Math.round((dynamicZ.current_rent || zp.baseline_monthly_rent) / 1000)}k
                    </div>
                  ) : colorMetric === "population" ? (
                    <div className="text-[11px] font-semibold leading-tight">
                      {dynamicZ.population || Math.round(zp.housing_units_occupied * 2.8)}p
                    </div>
                  ) : (
                    <div className="text-[10px] font-medium capitalize opacity-90 truncate">
                      {dynamicZ.land_use.replace("_", " ")}
                    </div>
                  )}

                  <div className="text-[9px] text-white/80 leading-none truncate">
                    {dynamicZ.real_buildings_count !== undefined
                      ? `${dynamicZ.real_buildings_count} bldgs · ${dynamicZ.housing_units_total}u`
                      : dynamicZ.housing_units_total > 0
                      ? `${dynamicZ.housing_units_occupied}/${dynamicZ.housing_units_total}u`
                      : `${dynamicZ.jobs_capacity} jobs`}
                  </div>
                </div>

                {/* Policy target badge */}
                {isAffectedByPolicy && (
                  <span className="absolute -top-1.5 -right-1.5 flex h-4 w-4 items-center justify-center rounded-full bg-purple-500 text-[9px] font-black text-white shadow">
                    ★
                  </span>
                )}
              </div>
            );
          })}
        </div>
      </div>

      {/* Map Legend and Instructions */}
      <div className="mt-4 flex flex-wrap items-center justify-between gap-3 text-xs text-slate-400">
        <div className="flex flex-wrap items-center gap-3">
          <div className="flex items-center gap-1.5">
            <span className="h-3 w-3 rounded bg-emerald-500"></span>
            <span>Residential</span>
          </div>
          <div className="flex items-center gap-1.5">
            <span className="h-3 w-3 rounded bg-blue-500"></span>
            <span>Commercial</span>
          </div>
          <div className="flex items-center gap-1.5">
            <span className="h-3 w-3 rounded bg-purple-500"></span>
            <span>Mixed-Use</span>
          </div>
          <div className="flex items-center gap-1.5">
            <span className="h-3 w-3 rounded bg-amber-500"></span>
            <span>Industrial</span>
          </div>
          <div className="flex items-center gap-1.5">
            <span className="h-3 w-3 rounded bg-emerald-700"></span>
            <span>Park</span>
          </div>
        </div>

        <div className="text-[11px] text-slate-400">
          <span className="font-medium text-slate-300">Tip:</span> Click zone to inspect · <span className="font-mono text-purple-400">Shift+Click</span> to add/remove from policy
        </div>
      </div>
    </div>
  );
};
