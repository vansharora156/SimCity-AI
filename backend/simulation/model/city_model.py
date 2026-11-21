"""
CityModel: Mesa-based Agent-Based Simulation for Urban Scenarios.
Simulates household relocation, rent feedback, travel times, and land-use policies
over a 10-year horizon with deterministic seed reproducibility.
"""

from typing import Any, Dict, List, Optional
import mesa
import numpy as np

from backend.simulation.agents.household import HouseholdAgent
from backend.simulation.markets.housing import HousingMarket
from backend.simulation.metrics.collector import (
    DISCLAIMER_TEXT,
    METRIC_UNITS,
    compute_yearly_metrics,
    compute_zone_breakdown,
)
from backend.spatial.geometry_ops import build_travel_time_matrix


class CityModel(mesa.Model):
    """
    SimCity AI Mesa simulation model.
    """

    def __init__(
        self,
        zones_data: List[Dict[str, Any]],
        agent_count: int = 1000,
        horizon_years: int = 10,
        policy_changes: Optional[List[Dict[str, Any]]] = None,
        seed: int = 42,
    ) -> None:
        super().__init__(seed=seed)
        self.year = 0
        self.horizon_years = horizon_years
        self.target_agent_count = agent_count
        self.policy_changes = policy_changes or []
        self.applied_policy_ids: set = set()

        # Housing market initialization
        self.market = HousingMarket(zones_data=zones_data)

        # Baseline travel time matrix (minutes)
        self.transit_corridor_zones: List[str] = []
        self.travel_time_matrix = build_travel_time_matrix(
            zone_records=zones_data,
            base_speed_kmh=25.0,
            transit_corridor_zones=self.transit_corridor_zones,
        )

        # Data collection history
        self.yearly_city_metrics: List[Dict[str, Any]] = []
        self.yearly_zone_metrics: Dict[int, List[Dict[str, Any]]] = {}

        # Initialize households
        self._initialize_population(zones_data)

        # Record initial snapshot (Year 0)
        self._record_snapshot()

    def _initialize_population(self, zones_data: List[Dict[str, Any]]) -> None:
        """Deterministically seed and assign households across available zones."""
        # Find eligible residential / mixed use zones with capacity
        res_zones = [
            z["zone_id"]
            for z in zones_data
            if z.get("housing_units_total", 0) > 0 and z.get("land_use") in ["residential", "mixed_use"]
        ]
        if not res_zones:
            # Fallback to any zone with capacity
            res_zones = [z["zone_id"] for z in zones_data if z.get("housing_units_total", 0) > 0]

        # Weights by capacity
        weights = [self.market.zones[zid]["housing_units_total"] for zid in res_zones]
        total_capacity = sum(weights)
        if total_capacity <= 0:
            raise ValueError("Total housing capacity across zones is 0; cannot seed population.")

        # Cap agent count at total available housing capacity
        actual_agent_count = min(self.target_agent_count, total_capacity)

        # Work zones with job capacities
        job_zones = [z["zone_id"] for z in zones_data if z.get("jobs_capacity", 0) > 0]
        job_weights = [self.market.zones[zid]["jobs_capacity"] for zid in job_zones]

        occupancy_counter: Dict[str, int] = {zid: 0 for zid in self.market.zone_ids}

        for i in range(actual_agent_count):
            # Select home zone with available capacity
            eligible_res = [zid for zid in res_zones if occupancy_counter[zid] < self.market.zones[zid]["housing_units_total"]]
            if not eligible_res:
                break
            el_weights = [self.market.zones[zid]["housing_units_total"] for zid in eligible_res]
            home_zone = self.random.choices(eligible_res, weights=el_weights)[0]
            occupancy_counter[home_zone] += 1

            # Demographics
            hh_size = self.random.choices([1, 2, 3, 4, 5], weights=[0.25, 0.35, 0.22, 0.13, 0.05])[0]

            # Income distribution: realistic urban tier (INR ~300k to 1.8M/yr)
            annual_income = round(self.random.lognormvariate(mu=13.3, sigma=0.45), -2)

            employed = self.random.random() < 0.85
            work_zone = None
            if employed and job_zones:
                work_zone = self.random.choices(job_zones, weights=job_weights)[0]

            tenure = "owner" if self.random.random() < 0.28 else "renter"
            commute_mode = self.random.choices(["transit", "car", "walk"], weights=[0.60, 0.25, 0.15])[0]
            mobility_pref = round(self.random.uniform(0.04, 0.14), 3)

            agent = HouseholdAgent(
                model=self,
                agent_id=i + 1,
                household_size=hh_size,
                annual_income=annual_income,
                home_zone_id=home_zone,
                work_zone_id=work_zone,
                employed=employed,
                tenure=tenure,
                commute_mode=commute_mode,
                mobility_preference=mobility_pref,
            )

            # Initial financials and commute
            zone_rent = self.market.zones[home_zone]["current_rent"]
            agent.update_financials(zone_rent)

            if employed and work_zone:
                agent.commute_minutes = self.travel_time_matrix.get(home_zone, {}).get(work_zone, 15.0)
            else:
                agent.commute_minutes = 5.0

        # Synchronize market occupancy state
        self.market.set_occupancy(occupancy_counter)

    def _record_snapshot(self) -> None:
        """Capture metrics for current year."""
        agent_list = list(self.agents)
        city_m = compute_yearly_metrics(self.year, agent_list, self.market.zones)
        zone_m = compute_zone_breakdown(agent_list, self.market.zones)

        self.yearly_city_metrics.append(city_m)
        self.yearly_zone_metrics[self.year] = zone_m

    def step(self) -> None:
        """Execute one annual simulation step."""
        self.year += 1

        # 1. Apply any scheduled policy changes that have passed effective year + construction lag
        self._apply_pending_policies()

        # 2. Update market rents based on previous year's occupancy/scarcity
        self.market.update_rents()

        # 3. Update agent financials with newly adjusted rents
        for agent in self.agents:
            current_rent = self.market.zones[agent.home_zone_id]["current_rent"]
            agent.update_financials(current_rent)
            if agent.employed and agent.work_zone_id:
                agent.commute_minutes = self.travel_time_matrix.get(agent.home_zone_id, {}).get(
                    agent.work_zone_id, 15.0
                )

        # 4. Determine searching agents
        searching_agents = [a for a in self.agents if a.evaluate_search_decision()]

        # 5. Resolve housing relocation and applications
        self.market.resolve_relocations(
            searching_agents=searching_agents,
            travel_time_matrix=self.travel_time_matrix,
            rng=self.random,
        )

        # 6. Post-relocation updates for successful movers
        for agent in self.agents:
            if agent.relocated_this_year:
                new_rent = self.market.zones[agent.home_zone_id]["current_rent"]
                agent.update_financials(new_rent)
                if agent.employed and agent.work_zone_id:
                    agent.commute_minutes = self.travel_time_matrix.get(agent.home_zone_id, {}).get(
                        agent.work_zone_id, 15.0
                    )

        # 7. Record snapshot for current year
        self._record_snapshot()

    def _apply_pending_policies(self) -> None:
        """Check and activate policies whose schedule has matured."""
        for policy in self.policy_changes:
            pid = policy.get("policy_id", str(id(policy)))
            if pid in self.applied_policy_ids:
                continue

            eff_year = policy.get("effective_year", 1)
            lag = policy.get("construction_lag_years", 0)
            active_from_year = eff_year + lag

            if self.year >= active_from_year:
                ptype = policy.get("policy_type", "rezone")
                affected_zones = policy.get("affected_zones", [])
                attrs = policy.get("attributes", {})

                if ptype == "rezone":
                    new_lu = attrs.get("new_land_use", "residential")
                    add_units = attrs.get("additional_housing_units", 100)
                    for item in affected_zones:
                        zid = item if isinstance(item, str) else item.get("zone_id")
                        if zid:
                            self.market.add_capacity(zid, add_units, new_land_use=new_lu)

                elif ptype == "transit_corridor":
                    corridor_zones = [
                        (item if isinstance(item, str) else item.get("zone_id"))
                        for item in affected_zones
                    ]
                    self.transit_corridor_zones.extend(corridor_zones)
                    # Recompute travel matrix with transit enhancement
                    zones_meta = [
                        {
                            "zone_id": zid,
                            "center_lat": z.get("center_lat", 28.61),
                            "center_lon": z.get("center_lon", 77.21),
                        }
                        for zid, z in self.market.zones.items()
                    ]
                    speed_mult = float(attrs.get("transit_speed_multiplier", 1.80))
                    self.travel_time_matrix = build_travel_time_matrix(
                        zone_records=zones_meta,
                        base_speed_kmh=25.0,
                        transit_corridor_zones=self.transit_corridor_zones,
                        transit_speed_multiplier=speed_mult,
                    )

                self.applied_policy_ids.add(pid)

    def run_simulation(self) -> Dict[str, Any]:
        """Execute full simulation up to horizon_years and return results."""
        while self.year < self.horizon_years:
            self.step()

        return {
            "horizon_years": self.horizon_years,
            "seed": self._seed,
            "units": METRIC_UNITS,
            "disclaimer": DISCLAIMER_TEXT,
            "city_metrics_by_year": self.yearly_city_metrics,
            "zone_metrics_by_year": self.yearly_zone_metrics,
        }
