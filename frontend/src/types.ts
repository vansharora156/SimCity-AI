export type LandUse = "residential" | "commercial" | "industrial" | "mixed_use" | "park";

export interface ZoneProperties {
  zone_id: string;
  name: string;
  row: number;
  col: number;
  land_use: LandUse;
  housing_units_total: number;
  housing_units_occupied: number;
  vacant_units?: number;
  jobs_capacity: number;
  baseline_monthly_rent: number;
  current_rent?: number;
  access_score: number;
  center_lon: number;
  center_lat: number;
  data_quality?: string;
  real_buildings_count?: number;
  metro_stations_count?: number;
  has_metro?: boolean;
  population?: number;
  mean_commute_min?: number;
  cost_burdened_pct?: number;
}

export interface ZoneFeature {
  type: "Feature";
  id: string;
  geometry: {
    type: "Polygon";
    coordinates: number[][][];
  };
  properties: ZoneProperties;
}

export interface FeatureCollection {
  type: "FeatureCollection";
  metadata?: {
    dataset_id: string;
    label: string;
    crs: string;
    model_version: string;
    rows?: number;
    cols?: number;
    zone_count: number;
    total_osm_buildings?: number;
    total_osm_road_edges?: number;
    metro_stations_count?: number;
    source?: string;
    ingested_at?: string;
  };
  features: ZoneFeature[];
}

export interface RealtimeMetrics {
  status: string;
  location: string;
  coordinates: { lat: number; lon: number };
  timestamp: string;
  temperature_c: number;
  humidity_pct: number;
  wind_speed_kmh: number;
  pm2_5: number;
  pm10: number;
  aqi_us: number;
  aqi_category: string;
  traffic_congestion_index: number;
  metro_status: string;
  source: string;
}

export interface PolicyChange {
  change_id?: string;
  scenario_id?: string;
  policy_type: "rezone" | "transit_corridor" | "density_bonus";
  effective_year: number;
  construction_lag_years: number;
  attributes: {
    new_land_use?: LandUse;
    additional_housing_units?: number;
    transit_speed_multiplier?: number;
  };
  affected_zones?: Array<{
    zone_id: string;
    row?: number;
    col?: number;
    overlap_ratio?: number;
  }>;
  affected_zone_ids?: string[];
  geometry?: {
    type: "Polygon";
    coordinates: number[][][];
  };
}

export interface AnnualMetrics {
  year: number;
  total_population: number;
  household_count: number;
  median_modeled_rent: number;
  mean_commute_min: number;
  cost_burdened_share_pct: number;
  relocation_rate_pct: number;
  displacement_risk_pct: number;
}

export interface PairedYearResult {
  year: number;
  baseline: AnnualMetrics;
  policy: AnnualMetrics;
  delta: Record<string, number>;
}

export interface RunResults {
  job_id: string;
  scenario_id: string;
  status: string;
  metadata: {
    model_version: string;
    data_version: string;
    seeds: number[];
    horizon_years: number;
    agent_count: number;
    policy_count: number;
    empirically_calibrated: boolean;
  };
  units: Record<string, string>;
  years: PairedYearResult[];
  zone_metrics: {
    baseline: Record<string, ZoneProperties[]>;
    policy: Record<string, ZoneProperties[]>;
  };
  uncertainty?: {
    seeds: number[];
    yearly_uncertainty: Array<{
      year: number;
      metrics: Record<
        string,
        {
          unit: string;
          baseline_mean: number;
          policy_mean: number;
          delta_mean: number;
          delta_std: number;
          delta_p10: number;
          delta_p90: number;
        }
      >;
    }>;
  };
  warnings: string[];
}
