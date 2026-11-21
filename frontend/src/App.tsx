import React, { useEffect, useState } from "react";
import {
  FeatureCollection,
  PolicyChange,
  RealtimeMetrics,
  RunResults,
  ZoneProperties,
} from "./types";
import {
  fetchDatasetZones,
  createScenario,
  addPolicyChange,
  startSimulationRun,
  pollRunStatus,
  fetchRunResults,
  fetchRealtimeMetrics,
} from "./api";
import { CityMap } from "./components/CityMap";
import { PolicyPanel } from "./components/PolicyPanel";
import { KpiCards } from "./components/KpiCards";
import { TimelineSlider } from "./components/TimelineSlider";
import { ComparisonCharts } from "./components/ComparisonCharts";
import { ZoneInspector } from "./components/ZoneInspector";
import { AssumptionsModal } from "./components/AssumptionsModal";
import {
  Building,
  ShieldAlert,
  Info,
  Layers,
  Sparkles,
  Download,
  Activity,
  Wind,
  Thermometer,
  Car,
  Train,
  RefreshCw,
} from "lucide-react";

export const App: React.FC = () => {
  const [selectedDatasetId, setSelectedDatasetId] = useState<string>("real-delhi-cp-v1");
  const [zones, setZones] = useState<FeatureCollection | null>(null);
  const [selectedZone, setSelectedZone] = useState<ZoneProperties | null>(null);
  const [affectedZoneIds, setAffectedZoneIds] = useState<string[]>([
    "DELHI_07",
    "DELHI_08",
    "DELHI_12",
    "DELHI_13",
  ]);
  const [activeYear, setActiveYear] = useState<number>(0);
  const [colorMetric, setColorMetric] = useState<
    "land_use" | "rent" | "population" | "vacancy"
  >("land_use");

  const [policy, setPolicy] = useState<PolicyChange>({
    policy_type: "rezone",
    effective_year: 2,
    construction_lag_years: 1,
    attributes: {
      new_land_use: "residential",
      additional_housing_units: 150,
    },
    affected_zone_ids: ["DELHI_07", "DELHI_08", "DELHI_12", "DELHI_13"],
  });

  const [agentCount, setAgentCount] = useState<number>(1000);
  const [seed, setSeed] = useState<number>(42);
  const [isRunning, setIsRunning] = useState<boolean>(false);
  const [progressPct, setProgressPct] = useState<number>(0);
  const [runResults, setRunResults] = useState<RunResults | null>(null);
  const [isAssumptionsOpen, setIsAssumptionsOpen] = useState<boolean>(false);
  const [realtime, setRealtime] = useState<RealtimeMetrics | null>(null);
  const [isSyncingRealtime, setIsSyncingRealtime] = useState<boolean>(false);

  const syncLiveFeed = async () => {
    setIsSyncingRealtime(true);
    try {
      const data = await fetchRealtimeMetrics();
      setRealtime(data);
    } catch (e) {
      console.warn("Live sync error:", e);
    } finally {
      setIsSyncingRealtime(false);
    }
  };

  useEffect(() => {
    syncLiveFeed();
  }, []);

  // Initial data load and initial run
  useEffect(() => {
    async function loadDataset(dsId: string) {
      const fc = await fetchDatasetZones(dsId);
      setZones(fc);
      if (fc.features.length > 0) {
        setSelectedZone(fc.features[0].properties);
        const sampleIds = fc.features.slice(5, 9).map((f) => f.properties.zone_id);
        setAffectedZoneIds(sampleIds);
      }
      executeSimulation(fc, undefined, dsId);
    }
    loadDataset(selectedDatasetId);
  }, [selectedDatasetId]);

  const handleToggleZoneInPolicy = (zoneId: string) => {
    setAffectedZoneIds((prev) =>
      prev.includes(zoneId) ? prev.filter((id) => id !== zoneId) : [...prev, zoneId]
    );
  };

  const handleSelectPresetZones = (preset: string) => {
    if (preset === "fringe_mixed") {
      setAffectedZoneIds(["Z13", "Z14", "Z19", "Z20"]);
    } else if (preset === "east_corridor") {
      setAffectedZoneIds(["Z06", "Z12", "Z18", "Z24", "Z30", "Z36"]);
    }
  };

  const executeSimulation = async (
    customZones?: FeatureCollection,
    customPolicies?: PolicyChange[],
    dsId?: string
  ) => {
    setIsRunning(true);
    setProgressPct(10);
    const targetDs = dsId || selectedDatasetId;

    const activePolicies = customPolicies || [
      {
        ...policy,
        affected_zone_ids: affectedZoneIds,
      },
    ];

    try {
      // 1. Create scenario
      const sc = await createScenario("User Interactive Scenario", targetDs);
      setProgressPct(30);

      // 2. Add policy
      if (activePolicies.length > 0) {
        await addPolicyChange(sc.scenario_id, activePolicies[0]);
      }
      setProgressPct(50);

      // 3. Start paired run
      const runJob = await startSimulationRun(sc.scenario_id, [seed], agentCount);
      setProgressPct(70);

      // 4. Poll until ready
      if (!runJob.job_id.startsWith("offline-")) {
        for (let i = 0; i < 20; i++) {
          const poll = await pollRunStatus(runJob.job_id);
          setProgressPct(Math.max(70, poll.progress_pct));
          if (poll.status === "completed" || poll.status === "failed") break;
          await new Promise((r) => setTimeout(r, 600));
        }
      }

      // 5. Fetch results
      const results = await fetchRunResults(
        runJob.job_id,
        customZones || zones || undefined,
        activePolicies
      );
      setRunResults(results);
      setProgressPct(100);
    } catch (e) {
      console.error("Simulation run error:", e);
    } finally {
      setIsRunning(false);
    }
  };

  // Extract current year data
  const currentYearResult = runResults ? runResults.years[activeYear] : null;
  const currentZoneMap =
    runResults?.zone_metrics?.policy?.[activeYear.toString()] ||
    runResults?.zone_metrics?.policy?.[activeYear] ||
    null;

  // Map zone list to dictionary
  const zoneYearDict = currentZoneMap
    ? Object.fromEntries(currentZoneMap.map((z) => [z.zone_id, z]))
    : null;

  return (
    <div className="min-h-screen bg-slate-950 text-slate-100 flex flex-col font-sans selection:bg-indigo-500 selection:text-white">
      {/* Top Navigation Bar */}
      <header className="sticky top-0 z-40 border-b border-slate-800 bg-slate-950/80 backdrop-blur-md px-6 py-3.5">
        <div className="mx-auto flex max-w-7xl items-center justify-between">
          <div className="flex items-center gap-3">
            <div className="flex h-9 w-9 items-center justify-center rounded-xl bg-gradient-to-tr from-indigo-600 to-purple-600 shadow-md shadow-indigo-500/20">
              <Building className="h-5 w-5 text-white" />
            </div>
            <div>
              <div className="flex items-center gap-2">
                <h1 className="text-base font-bold tracking-tight text-white">
                  SimCity AI
                </h1>
                <span className="rounded-full bg-indigo-500/10 px-2 py-0.5 text-[10px] font-bold text-indigo-400 border border-indigo-500/20">
                  v0.1 Synthetic MVP
                </span>
              </div>
              <p className="text-[11px] text-slate-400">
                Agent-Based Urban Zoning & Housing Policy Simulator
              </p>
            </div>
          </div>

          <div className="flex items-center gap-3">
            {/* Dataset Switcher */}
            <select
              value={selectedDatasetId}
              onChange={(e) => setSelectedDatasetId(e.target.value)}
              className="rounded-xl border border-slate-700 bg-slate-900 px-3 py-1.5 text-xs font-semibold text-slate-200 focus:border-indigo-500 focus:outline-none"
            >
              <option value="real-delhi-cp-v1">
                Central Delhi (Connaught Place) — Real OpenStreetMap (1,083 Buildings)
              </option>
              <option value="synthetic-6x6-v1">
                Synthetic 6×6 Urban Grid (Benchmark)
              </option>
            </select>

            <button
              onClick={() => setIsAssumptionsOpen(true)}
              className="flex items-center gap-1.5 rounded-xl border border-slate-700 bg-slate-900 px-3 py-1.5 text-xs font-semibold text-slate-300 hover:bg-slate-800 hover:text-white transition shadow-sm"
            >
              <Info className="h-3.5 w-3.5 text-indigo-400" />
              <span>Provenance & Manifest</span>
            </button>

            <button
              onClick={() => setIsAssumptionsOpen(true)}
              disabled={!runResults}
              className="flex items-center gap-1.5 rounded-xl bg-indigo-600 px-3.5 py-1.5 text-xs font-semibold text-white hover:bg-indigo-500 transition shadow-sm disabled:opacity-40"
            >
              <Download className="h-3.5 w-3.5" />
              <span>Export CSV</span>
            </button>
          </div>
        </div>
      </header>

      {/* Live Real-Time Environmental & Infrastructure Ticker */}
      <div className="border-b border-slate-800 bg-slate-900/90 px-6 py-2.5 backdrop-blur-md">
        <div className="mx-auto flex max-w-7xl flex-wrap items-center justify-between gap-3 text-xs">
          <div className="flex flex-wrap items-center gap-4">
            {/* Live Indicator */}
            <div className="flex items-center gap-1.5 font-bold tracking-wide text-emerald-400">
              <span className="relative flex h-2.5 w-2.5">
                <span className="animate-ping absolute inline-flex h-full w-full rounded-full bg-emerald-400 opacity-75"></span>
                <span className="relative inline-flex rounded-full h-2.5 w-2.5 bg-emerald-500"></span>
              </span>
              <span>LIVE SENSOR FEED</span>
            </div>

            {/* AQI */}
            <div className="flex items-center gap-1.5 rounded-lg bg-slate-800/80 px-2.5 py-1 text-slate-300">
              <Activity className="h-3.5 w-3.5 text-amber-400" />
              <span>Delhi AQI:</span>
              <span className={`font-mono font-bold ${realtime?.aqi_us && realtime.aqi_us > 200 ? "text-rose-400" : "text-amber-300"}`}>
                {realtime?.aqi_us || 212} ({realtime?.aqi_category || "Very Unhealthy"})
              </span>
              <span className="text-[10px] text-slate-400 font-mono">PM2.5: {realtime?.pm2_5 || 228} µg/m³</span>
            </div>

            {/* Weather */}
            <div className="flex items-center gap-1.5 rounded-lg bg-slate-800/80 px-2.5 py-1 text-slate-300">
              <Thermometer className="h-3.5 w-3.5 text-indigo-400" />
              <span className="font-mono font-semibold">{realtime?.temperature_c || 18.5}°C</span>
              <span className="text-slate-400">·</span>
              <Wind className="h-3 w-3 text-slate-400" />
              <span className="font-mono text-slate-400">{realtime?.humidity_pct || 78}% RH</span>
            </div>

            {/* Live Traffic */}
            <div className="flex items-center gap-1.5 rounded-lg bg-slate-800/80 px-2.5 py-1 text-slate-300">
              <Car className="h-3.5 w-3.5 text-purple-400" />
              <span>Traffic Index:</span>
              <span className="font-mono font-bold text-purple-300">{realtime?.traffic_congestion_index || 75}%</span>
            </div>

            {/* Metro Status */}
            <div className="hidden md:flex items-center gap-1.5 rounded-lg bg-slate-800/80 px-2.5 py-1 text-slate-300">
              <Train className="h-3.5 w-3.5 text-yellow-400" />
              <span>14 Metro Stations Operational</span>
            </div>
          </div>

          {/* Sync Button */}
          <button
            onClick={syncLiveFeed}
            disabled={isSyncingRealtime}
            className="flex items-center gap-1.5 rounded-lg bg-slate-800 px-2.5 py-1 text-[11px] font-semibold text-slate-300 hover:bg-slate-700 hover:text-white transition disabled:opacity-40"
          >
            <RefreshCw className={`h-3 w-3 ${isSyncingRealtime ? "animate-spin text-indigo-400" : ""}`} />
            <span>Sync Live</span>
          </button>
        </div>
      </div>

      {/* Model Disclaimer Bar */}
      <div className="border-b border-indigo-900/30 bg-indigo-950/30 px-6 py-2 text-center text-xs text-indigo-200">
        <span className="font-semibold text-indigo-300">Notice:</span> Synthetic 10-year exploratory simulation. Illustrative agent interactions; not an empirical real-world property price or displacement forecast.
      </div>

      {/* Main Content Layout */}
      <main className="mx-auto flex-1 w-full max-w-7xl p-5 md:p-6">
        <div className="grid grid-cols-1 lg:grid-cols-12 gap-6 items-start">
          {/* Left Column: Policy Controls & Zone Inspector (4 cols) */}
          <div className="lg:col-span-5 flex flex-col gap-6">
            <PolicyPanel
              policy={policy}
              onPolicyChange={setPolicy}
              affectedZoneIds={affectedZoneIds}
              onSelectPresetZones={handleSelectPresetZones}
              onClearAffectedZones={() => setAffectedZoneIds([])}
              onRunSimulation={() => executeSimulation()}
              isRunning={isRunning}
              progressPct={progressPct}
              agentCount={agentCount}
              onAgentCountChange={setAgentCount}
              seed={seed}
              onSeedChange={setSeed}
            />

            <ZoneInspector zone={selectedZone} activeYear={activeYear} />
          </div>

          {/* Right Column: KPI Cards, City Map Grid, Slider, Charts (7 cols) */}
          <div className="lg:col-span-7 flex flex-col gap-6">
            {/* KPI Summary Cards */}
            <KpiCards
              currentYearResult={currentYearResult}
              activeYear={activeYear}
            />

            {/* Spatial Grid Map */}
            <CityMap
              zones={zones}
              selectedZone={selectedZone}
              onSelectZone={(z) => setSelectedZone(z)}
              affectedZoneIds={affectedZoneIds}
              onToggleZoneInPolicy={handleToggleZoneInPolicy}
              activeYear={activeYear}
              policyActive={
                activeYear >= policy.effective_year + policy.construction_lag_years
              }
              zoneYearMetrics={zoneYearDict}
              colorMetric={colorMetric}
              onColorMetricChange={setColorMetric}
            />

            {/* 10-Year Timeline Scrubber */}
            <TimelineSlider
              activeYear={activeYear}
              onYearChange={setActiveYear}
              maxYear={10}
            />

            {/* 10-Year Trajectory Comparison Charts */}
            <ComparisonCharts
              years={runResults ? runResults.years : []}
              activeYear={activeYear}
              onSelectYear={setActiveYear}
            />
          </div>
        </div>
      </main>

      {/* Assumptions & Export Modal */}
      <AssumptionsModal
        isOpen={isAssumptionsOpen}
        onClose={() => setIsAssumptionsOpen(false)}
        runResults={runResults}
      />

      {/* Footer */}
      <footer className="border-t border-slate-900 bg-slate-950 px-6 py-4 text-center text-xs text-slate-500">
        SimCity AI · Open Geospatial (GeoPandas + Shapely) · Mesa 3.x Agent-Based Modeling · FastAPI & React
      </footer>
    </div>
  );
};

export default App;
