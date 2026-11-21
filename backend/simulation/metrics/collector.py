"""
Simulation Metrics Collector and Comparison Engine.
Computes citywide and per-zone aggregates, baseline vs. policy deltas,
and multi-seed sensitivity intervals.
"""

from typing import Any, Dict, List, Optional
import numpy as np


METRIC_UNITS = {
    "total_population": "persons",
    "household_count": "households",
    "median_modeled_rent": "INR/month",
    "mean_commute_min": "minutes",
    "cost_burdened_share_pct": "% households",
    "relocation_rate_pct": "% households/year",
    "displacement_risk_pct": "% households",
}

DISCLAIMER_TEXT = (
    "Illustrative scenario simulation. Values represent stylized agent-based interactions "
    "and should not be interpreted as empirical real-world property or displacement forecasts."
)


def compute_yearly_metrics(year: int, agents: List[Any], zones_dict: Dict[str, Any]) -> Dict[str, Any]:
    """Calculate aggregate citywide metrics for a single simulation year."""
    if not agents:
        return {
            "year": year,
            "total_population": 0,
            "household_count": 0,
            "median_modeled_rent": 0.0,
            "mean_commute_min": 0.0,
            "cost_burdened_share_pct": 0.0,
            "relocation_rate_pct": 0.0,
            "displacement_risk_pct": 0.0,
        }

    total_pop = sum(a.household_size for a in agents)
    n_households = len(agents)

    rents = [a.rent_paid for a in agents]
    median_rent = float(np.median(rents)) if rents else 0.0

    commutes = [a.commute_minutes for a in agents if a.employed]
    mean_commute = float(np.mean(commutes)) if commutes else 0.0

    burdened_count = sum(1 for a in agents if a.is_cost_burdened)
    cost_burdened_pct = (burdened_count / n_households) * 100.0

    relocated_count = sum(1 for a in agents if a.relocated_this_year)
    relocation_pct = (relocated_count / n_households) * 100.0

    displaced_count = sum(1 for a in agents if a.displacement_risk)
    displacement_risk_pct = (displaced_count / n_households) * 100.0

    return {
        "year": year,
        "total_population": int(total_pop),
        "household_count": int(n_households),
        "median_modeled_rent": round(median_rent, 2),
        "mean_commute_min": round(mean_commute, 2),
        "cost_burdened_share_pct": round(cost_burdened_pct, 2),
        "relocation_rate_pct": round(relocation_pct, 2),
        "displacement_risk_pct": round(displacement_risk_pct, 2),
    }


def compute_zone_breakdown(agents: List[Any], zones_dict: Dict[str, Any]) -> List[Dict[str, Any]]:
    """Compute per-zone spatial statistics for map visualization and timeline inspection."""
    zone_stats: Dict[str, Dict[str, Any]] = {}

    for zid, z in zones_dict.items():
        total_units = z["housing_units_total"]
        occupied_units = z["housing_units_occupied"]
        vacant_units = max(0, total_units - occupied_units)
        vacancy_rate = round((vacant_units / max(1, total_units)) * 100.0, 2)

        zone_stats[zid] = {
            "zone_id": zid,
            "land_use": z["land_use"],
            "housing_units_total": total_units,
            "housing_units_occupied": occupied_units,
            "vacant_units": vacant_units,
            "vacancy_rate_pct": vacancy_rate,
            "current_rent": z["current_rent"],
            "access_score": z["access_score"],
            "population": 0,
            "household_count": 0,
            "commutes": [],
            "burdened_count": 0,
        }

    for a in agents:
        zid = a.home_zone_id
        if zid in zone_stats:
            zone_stats[zid]["population"] += a.household_size
            zone_stats[zid]["household_count"] += 1
            if a.employed:
                zone_stats[zid]["commutes"].append(a.commute_minutes)
            if a.is_cost_burdened:
                zone_stats[zid]["burdened_count"] += 1

    result: List[Dict[str, Any]] = []
    for zid, item in zone_stats.items():
        hh_count = item["household_count"]
        mean_commute = float(np.mean(item["commutes"])) if item["commutes"] else 0.0
        burdened_pct = (item["burdened_count"] / max(1, hh_count)) * 100.0 if hh_count > 0 else 0.0

        result.append({
            "zone_id": zid,
            "land_use": item["land_use"],
            "population": item["population"],
            "household_count": hh_count,
            "housing_units_total": item["housing_units_total"],
            "housing_units_occupied": item["housing_units_occupied"],
            "vacant_units": item["vacant_units"],
            "vacancy_rate_pct": item["vacancy_rate_pct"],
            "median_rent": item["current_rent"],
            "mean_commute_min": round(mean_commute, 2),
            "cost_burdened_pct": round(burdened_pct, 2),
            "access_score": item["access_score"],
        })

    return sorted(result, key=lambda x: x["zone_id"])


def compute_paired_comparison(
    baseline_years: List[Dict[str, Any]],
    policy_years: List[Dict[str, Any]],
) -> List[Dict[str, Any]]:
    """
    Compute delta = policy - baseline for each year.
    Returns merged annual records with baseline, policy, and delta metrics.
    """
    paired: List[Dict[str, Any]] = []
    base_map = {item["year"]: item for item in baseline_years}
    policy_map = {item["year"]: item for item in policy_years}

    all_years = sorted(set(base_map.keys()).union(policy_map.keys()))

    metric_keys = [
        "total_population",
        "household_count",
        "median_modeled_rent",
        "mean_commute_min",
        "cost_burdened_share_pct",
        "relocation_rate_pct",
        "displacement_risk_pct",
    ]

    for y in all_years:
        b = base_map.get(y, {})
        p = policy_map.get(y, {})

        deltas = {}
        for k in metric_keys:
            val_p = p.get(k, 0.0)
            val_b = b.get(k, 0.0)
            deltas[k] = round(val_p - val_b, 3)

        paired.append({
            "year": y,
            "baseline": b,
            "policy": p,
            "delta": deltas,
        })

    return paired


def aggregate_multiseed_runs(run_results_list: List[Dict[str, Any]]) -> Dict[str, Any]:
    """
    Aggregate paired runs across multiple seeds.
    Computes mean, standard deviation, and 10th/90th percentile uncertainty bounds.
    """
    if not run_results_list:
        return {}

    seeds = [r.get("seed", 42) for r in run_results_list]
    num_years = len(run_results_list[0]["yearly_comparison"])
    metric_keys = [
        "total_population",
        "median_modeled_rent",
        "mean_commute_min",
        "cost_burdened_share_pct",
        "relocation_rate_pct",
        "displacement_risk_pct",
    ]

    yearly_uncertainty: List[Dict[str, Any]] = []

    for y_idx in range(num_years):
        year_num = run_results_list[0]["yearly_comparison"][y_idx]["year"]
        year_record: Dict[str, Any] = {"year": year_num, "metrics": {}}

        for k in metric_keys:
            base_vals = [r["yearly_comparison"][y_idx]["baseline"].get(k, 0.0) for r in run_results_list]
            policy_vals = [r["yearly_comparison"][y_idx]["policy"].get(k, 0.0) for r in run_results_list]
            delta_vals = [r["yearly_comparison"][y_idx]["delta"].get(k, 0.0) for r in run_results_list]

            year_record["metrics"][k] = {
                "unit": METRIC_UNITS.get(k, ""),
                "baseline_mean": round(float(np.mean(base_vals)), 2),
                "policy_mean": round(float(np.mean(policy_vals)), 2),
                "delta_mean": round(float(np.mean(delta_vals)), 2),
                "delta_std": round(float(np.std(delta_vals)), 2),
                "delta_p10": round(float(np.percentile(delta_vals, 10)), 2),
                "delta_p90": round(float(np.percentile(delta_vals, 90)), 2),
            }

        yearly_uncertainty.append(year_record)

    return {
        "seeds": seeds,
        "seed_count": len(seeds),
        "yearly_uncertainty": yearly_uncertainty,
        "disclaimer": DISCLAIMER_TEXT,
    }
