"""
Household Agent definition for SimCity AI (Mesa 3.x).
Represents a synthetic household with demographic, income, and housing attributes.
"""

from typing import Any, Dict, Optional
import mesa


class HouseholdAgent(mesa.Agent):
    """
    Synthetic household agent.
    Not an identifiable real person; an abstract decision-making unit.
    """

    def __init__(
        self,
        model: mesa.Model,
        agent_id: int,
        household_size: int,
        annual_income: float,
        home_zone_id: str,
        work_zone_id: Optional[str] = None,
        employed: bool = True,
        tenure: str = "renter",
        commute_mode: str = "transit",
        mobility_preference: float = 0.08,
    ) -> None:
        super().__init__(model)
        self.agent_id = agent_id
        self.household_size = household_size
        self.annual_income = annual_income
        # Monthly income and max housing budget (~35% of monthly income)
        self.monthly_income = max(1.0, annual_income / 12.0)
        self.max_monthly_housing_budget = round(self.monthly_income * 0.35, 2)

        self.home_zone_id = home_zone_id
        self.work_zone_id = work_zone_id
        self.employed = employed
        self.tenure = tenure  # "renter" or "owner"
        self.commute_mode = commute_mode  # "transit", "car", "walk"
        self.mobility_preference = mobility_preference

        # Dynamic state updated each year
        self.rent_paid: float = 0.0
        self.commute_minutes: float = 15.0
        self.cost_burden: float = 0.0
        self.is_cost_burdened: bool = False
        self.relocated_this_year: bool = False
        self.displacement_risk: bool = False

    def update_financials(self, zone_rent: float) -> None:
        """Update current rent paid and housing cost burden."""
        if self.tenure == "owner":
            # Owners pay ~50% of zone market rent as maintenance/taxes/mortgage proxy
            self.rent_paid = round(zone_rent * 0.50, 2)
        else:
            self.rent_paid = round(zone_rent, 2)

        self.cost_burden = round(self.rent_paid / self.monthly_income, 4)
        self.is_cost_burdened = self.cost_burden > 0.30

    def evaluate_search_decision(self) -> bool:
        """
        Decide whether to search for a new home this year.
        Search probability increases with cost burden pressure.
        """
        self.relocated_this_year = False
        self.displacement_risk = False

        if self.tenure == "owner":
            # Owners have high residential inertia
            search_prob = self.mobility_preference * 0.25
        else:
            # Renters: baseline mobility plus cost-burden escalator
            search_prob = self.mobility_preference
            if self.cost_burden > 0.45:
                # Severe affordability distress
                search_prob += 0.40
            elif self.cost_burden > 0.30:
                # Moderate affordability burden
                search_prob += 0.18

        return self.model.random.random() < min(0.85, search_prob)

    def to_dict(self) -> Dict[str, Any]:
        """Serialize agent state."""
        return {
            "agent_id": self.agent_id,
            "household_size": self.household_size,
            "annual_income": self.annual_income,
            "monthly_income": self.monthly_income,
            "max_housing_budget": self.max_monthly_housing_budget,
            "home_zone_id": self.home_zone_id,
            "work_zone_id": self.work_zone_id,
            "employed": self.employed,
            "tenure": self.tenure,
            "commute_mode": self.commute_mode,
            "rent_paid": self.rent_paid,
            "commute_minutes": self.commute_minutes,
            "cost_burden": self.cost_burden,
            "is_cost_burdened": self.is_cost_burdened,
            "relocated_this_year": self.relocated_this_year,
            "displacement_risk": self.displacement_risk,
        }
