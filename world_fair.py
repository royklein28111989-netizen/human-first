import json
from decimal import Decimal, InvalidOperation


class WorldFair:
    def __init__(self, budget):
        self.budget = self._number(budget, "budget")
        self.regions = []

    @staticmethod
    def _number(value, label):
        if isinstance(value, bool):
            raise ValueError(f"{label} muss eine nicht negative Zahl sein")

        try:
            number = Decimal(str(value))
        except (InvalidOperation, ValueError):
            raise ValueError(f"{label} muss eine nicht negative Zahl sein") from None

        if not number.is_finite() or number < 0:
            raise ValueError(f"{label} muss eine endliche, nicht negative Zahl sein")

        return number

    def add_region(
        self,
        name,
        people_in_need,
        monthly_cost,
        months,
        severity
    ):
        self.regions.append({
            "name": name,
            "people": self._number(people_in_need, "people_in_need"),
            "monthly_cost": self._number(monthly_cost, "monthly_cost"),
            "months": self._number(months, "months"),
            "severity": self._number(severity, "severity"),
        })

    def calculate_distribution(self):
        remaining_budget = self.budget

        for region in self.regions:
            region["need"] = (
                region["people"]
                * region["monthly_cost"]
                * region["months"]
            )
            region["allocated"] = Decimal("0")

        active = [r for r in self.regions if r["need"] > 0]

        while remaining_budget > 0 and active:
            total_weight = sum(
                (r["need"] - r["allocated"]) * r["severity"]
                for r in active
            )

            if total_weight <= 0:
                break

            distributed = Decimal("0")
            any_region_capped = False

            for region in active:
                missing = region["need"] - region["allocated"]
                share = (
                    remaining_budget
                    * missing
                    * region["severity"]
                    / total_weight
                )

                if share >= missing:
                    amount = missing
                    any_region_capped = True
                else:
                    amount = share

                region["allocated"] += amount
                distributed += amount

            if distributed <= 0:
                break

            if not any_region_capped:
                remaining_budget = Decimal("0")
                break

            remaining_budget -= distributed
            active = [
                r for r in active
                if r["allocated"] < r["need"]
            ]

        return self.report(remaining_budget)

    @staticmethod
    def _display_amount(value):
        return round(float(value), 2)

    def report(self, remaining):
        return {
            "system": "WORLD FAIR",
            "total_budget": self._display_amount(self.budget),
            "distributed": self._display_amount(self.budget - remaining),
            "remaining": self._display_amount(remaining),
            "allocations": [
                {
                    "region": region["name"],
                    "need": self._display_amount(region["need"]),
                    "allocated": self._display_amount(region["allocated"]),
                    "unfunded": self._display_amount(
                        region["need"] - region["allocated"]
                    ),
                }
                for region in self.regions
            ],
        }


if __name__ == "__main__":
    world = WorldFair(1_000_000_000)

    world.add_region("Region A", 1_000_000, 40, 12, 5)
    world.add_region("Region B", 500_000, 30, 12, 4)
    world.add_region("Region C", 2_000_000, 25, 12, 3)
    world.add_region("Region D", 300_000, 50, 12, 5)

    print(json.dumps(
        world.calculate_distribution(),
        indent=4,
        ensure_ascii=False
    ))
