"""
Housing Market and Relocation Allocation Module.
Handles zone capacities, vacancy tracking, rent price adjustments,
and deterministic matching of searching households.
"""

import math
from typing import Any, Dict, List, Optional, Tuple
import numpy as np


class HousingMarket:
    """
    Manages zone-level housing supply, vacancies, market rent adjustments,
    and matching searching households to available vacancies.
    """

    def __init__(
        self,
        zones_data: List[Dict[str, Any]],
        alpha: float = 0.06,  # rent adjustment sensitivity
        min_rent_floor_ratio: float = 0.50,
        max_rent_ceiling_ratio: float = 2.50,
    ) -> None:
        self.alpha = alpha
        self.min_rent_floor_ratio = min_rent_floor_ratio
        self.max_rent_ceiling_ratio = max_rent_ceiling_ratio

        # Store baseline definitions and mutable state
        self.zone_ids: List[str] = []
        self.zones: Dict[str, Dict[str, Any]] = {}
        self.initial_rents: Dict[str, float] = {}

        for z in zones_data:
            zid = z["zone_id"]
            self.zone_ids.append(zid)
            total_units = int(z.get("housing_units_total", 0))
            base_rent = float(z.get("baseline_monthly_rent", 15000.0))
            self.initial_rents[zid] = base_rent

            self.zones[zid] = {
                "zone_id": zid,
                "land_use": z.get("land_use", "residential"),
                "housing_units_total": total_units,
                "housing_units_occupied": 0,
                "jobs_capacity": int(z.get("jobs_capacity", 0)),
                "current_rent": base_rent,
                "access_score": float(z.get("access_score", 0.5)),
                "unmet_demand_last_year": 0,
            }

    def get_vacancies(self, zone_id: str) -> int:
        """Return available vacant units in a zone."""
        z = self.zones[zone_id]
        return max(0, z["housing_units_total"] - z["housing_units_occupied"])

    def add_capacity(self, zone_id: str, additional_units: int, new_land_use: Optional[str] = None) -> None:
        """Increase housing unit capacity following a rezoning policy."""
        if zone_id in self.zones:
            self.zones[zone_id]["housing_units_total"] += max(0, additional_units)
            if new_land_use:
                self.zones[zone_id]["land_use"] = new_land_use

    def set_occupancy(self, occupancy_counts: Dict[str, int]) -> None:
        """Atomically synchronize occupied unit counts per zone."""
        for zid, count in occupancy_counts.items():
            if zid in self.zones:
                total = self.zones[zid]["housing_units_total"]
                if count > total:
                    raise ValueError(
                        f"Occupancy invariant violated: Zone {zid} has {count} households but only {total} units."
                    )
                self.zones[zid]["housing_units_occupied"] = count

    def update_rents(self) -> None:
        """
        Update market rent for each zone based on scarcity and unmet demand.
        scarcity = clamp((demand - vacant_units) / total_units, -1, 1)
        rent(t+1) = clamp(rent(t) * (1 + alpha * scarcity), floor, ceiling)
        """
        for zid, z in self.zones.items():
            total = z["housing_units_total"]
            if total <= 0:
                continue

            occupied = z["housing_units_occupied"]
            vacant = total - occupied
            demand = occupied + z.get("unmet_demand_last_year", 0)

            # Scarcity metric bounded [-1.0, 1.0]
            scarcity = max(-1.0, min(1.0, (demand - vacant) / max(1.0, float(total))))

            base_rent = self.initial_rents[zid]
            floor_rent = base_rent * self.min_rent_floor_ratio
            ceiling_rent = base_rent * self.max_rent_ceiling_ratio

            old_rent = z["current_rent"]
            new_rent = old_rent * (1.0 + self.alpha * scarcity)
            z["current_rent"] = round(max(floor_rent, min(ceiling_rent, new_rent)), 2)

            # Reset unmet demand tracker for next step
            z["unmet_demand_last_year"] = 0

    def compute_relocation_utility(
        self,
        agent: Any,
        candidate_zone_id: str,
        travel_time_matrix: Dict[str, Dict[str, float]],
        w_access: float = 1.2,
        w_rent: float = 2.0,
        w_commute: float = 1.5,
        w_stay_inertia: float = 0.8,
    ) -> float:
        """
        Compute utility of candidate zone for agent.
        utility = w_a * access - w_r * (rent / income) - w_c * (commute / 60) + stay_bonus
        """
        z = self.zones[candidate_zone_id]
        rent = z["current_rent"]
        access = z["access_score"]

        # Commute time calculation
        if agent.employed and agent.work_zone_id:
            commute_min = travel_time_matrix.get(candidate_zone_id, {}).get(agent.work_zone_id, 15.0)
        else:
            commute_min = 10.0

        # Rent burden ratio
        rent_ratio = rent / max(1.0, agent.monthly_income)

        # Inertia bonus if choosing to remain in current zone
        stay_bonus = w_stay_inertia if candidate_zone_id == agent.home_zone_id else 0.0

        utility = (
            (w_access * access)
            - (w_rent * rent_ratio)
            - (w_commute * (commute_min / 60.0))
            + stay_bonus
        )
        return float(utility)

    def resolve_relocations(
        self,
        searching_agents: List[Any],
        travel_time_matrix: Dict[str, Dict[str, float]],
        rng: Any,
    ) -> Tuple[int, int]:
        """
        Resolve relocation searches across feasible zones using deterministic lottery.
        Returns: (successful_moves, displaced_agents_count)
        """
        # Step 1: Collect preferred feasible choices for searching agents
        # An agent's application queue: candidate_zone_id -> list of agents
        applications: Dict[str, List[Any]] = {zid: [] for zid in self.zone_ids}
        displaced_count = 0

        for agent in searching_agents:
            candidates: List[Tuple[str, float]] = []

            # Current home is always an option to evaluate
            curr_util = self.compute_relocation_utility(agent, agent.home_zone_id, travel_time_matrix)
            candidates.append((agent.home_zone_id, curr_util))

            # Feasible zones: total units > 0, vacancies > 0, rent within budget with tolerance
            for zid, z in self.zones.items():
                if zid == agent.home_zone_id:
                    continue
                if z["housing_units_total"] <= 0:
                    continue
                if self.get_vacancies(zid) <= 0:
                    continue
                # Budget constraint
                if z["current_rent"] > agent.max_monthly_housing_budget * 1.15:
                    continue

                util = self.compute_relocation_utility(agent, zid, travel_time_matrix)
                # Random utility epsilon for heterogeneity
                util += rng.uniform(-0.10, 0.10)
                candidates.append((zid, util))

            if len(candidates) <= 1:
                # No feasible alternative found outside current home
                if agent.cost_burden > 0.40 and agent.tenure == "renter":
                    agent.displacement_risk = True
                    displaced_count += 1
                continue

            # Softmax selection over feasible candidate zones
            max_u = max(c[1] for c in candidates)
            exp_u = [math.exp(c[1] - max_u) for c in candidates]
            sum_exp = sum(exp_u)
            probs = [e / sum_exp for e in exp_u]

            chosen_idx = rng.choices(range(len(candidates)), weights=probs)[0]
            chosen_zone_id = candidates[chosen_idx][0]

            if chosen_zone_id != agent.home_zone_id:
                applications[chosen_zone_id].append(agent)

        # Step 2: Deterministic lottery allocation for oversubscribed zones
        successful_moves = 0
        for zid, applicants in applications.items():
            if not applicants:
                continue

            vacancies = self.get_vacancies(zid)
            if len(applicants) > vacancies:
                # Track unmet demand for price pressure
                self.zones[zid]["unmet_demand_last_year"] += (len(applicants) - vacancies)

            # Deterministic shuffle using model RNG
            rng.shuffle(applicants)
            accepted = applicants[:vacancies]

            for agent in accepted:
                old_home = agent.home_zone_id
                # Atomic update of occupancy
                self.zones[old_home]["housing_units_occupied"] = max(
                    0, self.zones[old_home]["housing_units_occupied"] - 1
                )
                self.zones[zid]["housing_units_occupied"] += 1

                agent.home_zone_id = zid
                agent.relocated_this_year = True
                successful_moves += 1

        return successful_moves, displaced_count
