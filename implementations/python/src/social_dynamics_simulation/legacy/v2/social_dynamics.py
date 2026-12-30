"""
Social Dynamics Simulation — Version 2.0.4
Persistent households, demographic turnover, seasonal storage and sharing norms.

V2 retains the V1 model and adds:
- persistent individuals, households and kin relationships;
- ageing, births and deaths with population regulation;
- household-managed seasonal food stores;
- food spoilage and storage capacity;
- inter-household sharing within temporary camps;
- a simple anti-hoarding sanction/redistribution rule;
- explicit prohibition of private land ownership and wealth inheritance.

This is a stylised experimental model, not a reconstruction or prediction.
Household stores are temporary custodial reserves, not alienable private
property. Extinct-household reserves are redistributed to surviving households
where possible; if none survive, they remain in the unallocated commons_store
ledger. The ledger is not automatically distributed to regulator-created
households. Children do not inherit stored wealth from parents.

Run:
    python social_dynamics.py
Optional:
    python social_dynamics.py --runs 30 --years 100 --population 200
"""

from __future__ import annotations
import argparse
from dataclasses import dataclass
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

from social_dynamics_simulation.core.validation.input_validation import (
    validate_config,
    require_integer,
    require_number,
)


@dataclass
class Config:
    population: int = 200
    households: int = 40
    camps: int = 10
    years: int = 100
    seasons_per_year: int = 4
    runs: int = 30
    resource_abundance: float = 1.65
    predictability: float = 0.75
    concentration: float = 0.25
    mobility: float = 0.50
    cooperation: float = 0.75
    sanction_strength: float = 0.50
    hoarding_threshold: float = 2.0
    storage_capacity_per_adult: float = 5.0
    spoilage_rate: float = 0.12
    skill_variation: float = 0.12
    cultural_skill_transmission: float = 0.35
    competitive_effort: float = 0.15
    annual_mortality: float = 0.025
    annual_birth_probability: float = 0.035
    target_population: int = 200
    subsistence_need: float = 1.0
    seed: int = 20261120

    def __post_init__(self):
        validate_config(self)

    def validate(self):
        validate_config(self)
        return self


def gini(values):
    raw = np.asarray(values)
    if raw.ndim != 1 or not np.issubdtype(raw.dtype, np.number):
        raise ValueError("values must be a one-dimensional numeric sequence")
    if not np.isfinite(raw).all():
        raise ValueError("values must contain only finite numbers")
    x = np.asarray(raw, dtype=float)
    x = np.clip(x, 0, None)
    if len(x) == 0 or x.sum() <= 1e-12:
        return 0.0
    x = np.sort(x)
    n = len(x)
    return float((2 * np.sum(np.arange(1, n + 1) * x) /
                  (n * x.sum())) - (n + 1) / n)


class Population:
    def __init__(self, cfg, rng):
        validate_config(cfg)
        if not isinstance(rng, np.random.Generator):
            raise ValueError("rng must be a numpy.random.Generator")
        self.cfg = cfg
        self.rng = rng
        self.next_id = 0
        self.next_household = 0
        self.people = {}
        self.households = {}
        # Unallocated communal custodial reserves. This is a bookkeeping
        # ledger, not a household-accessible pool or inheritable private wealth.
        self.commons_store = 0.0
        # Overflow is tracked as an inaccessible, perishable waste stock. It
        # decays at the configured spoilage rate rather than accumulating forever.
        self.overflow_stock = 0.0
        self.overflow_spoiled_total = 0.0
        # Initial population distributed across persistent kin households.
        sizes = np.full(cfg.households, cfg.population // cfg.households)
        sizes[:cfg.population % cfg.households] += 1
        for size in sizes:
            hid = self._new_household()
            for _ in range(int(size)):
                self._new_person(hid, age=int(rng.integers(18, 55)), skill=None)
        self.validate_state()

    def _new_household(self):
        hid = self.next_household
        self.next_household += 1
        self.households[hid] = {"members": [], "store": 0.0, "camp": 0}
        return hid

    def _new_person(self, hid, age, skill):
        pid = self.next_id
        self.next_id += 1
        if skill is None:
            skill = float(self.rng.lognormal(-0.5 * self.cfg.skill_variation**2,
                                             self.cfg.skill_variation))
        self.people[pid] = {"age": age, "household": hid, "skill": float(skill)}
        self.households[hid]["members"].append(pid)
        return pid

    def population_size(self):
        return len(self.people)

    def validate_state(self):
        """Check individual/household membership and resource-ledger invariants.

        This is an engineering diagnostic, not a scientific mechanism. It
        raises ValueError at the first malformed state and returns True when
        the population is internally consistent.
        """
        memberships = {}
        for household_id in self.households:
            household = self.households[household_id]
            if not isinstance(household, dict) or not isinstance(household.get("members"), list):
                raise ValueError(f"household {household_id} must contain a members list")
            members = household["members"]
            require_integer(f"household {household_id} ID", household_id, minimum=0)
            try:
                unique_members = set(members)
            except TypeError as exc:
                raise ValueError(f"household {household_id} members must be valid person IDs") from exc
            if len(members) != len(unique_members):
                raise ValueError(f"household {household_id} contains duplicate members")
            require_number(f"household {household_id} store", household.get("store"),
                           minimum=-1e-9)
            require_integer(f"household {household_id} camp", household.get("camp"), minimum=0)
            for person_id in members:
                require_integer(f"household {household_id} member ID", person_id, minimum=0)
                if person_id not in self.people:
                    raise ValueError(f"household {household_id} references missing person {person_id}")
                person = self.people[person_id]
                if not isinstance(person, dict) or person.get("household") != household_id:
                    raise ValueError(f"person {person_id} has inconsistent household ownership")
                memberships[person_id] = memberships.get(person_id, 0) + 1

        for person_id in self.people:
            person = self.people[person_id]
            require_integer("person ID", person_id, minimum=0)
            if memberships.get(person_id, 0) != 1:
                raise ValueError(f"person {person_id} must belong to exactly one household")
            require_integer(f"person {person_id} age", person.get("age"), minimum=0)
            require_number(f"person {person_id} skill", person.get("skill"), minimum=0.0)

        for ledger in ("commons_store", "overflow_stock", "overflow_spoiled_total"):
            require_number(ledger, getattr(self, ledger), minimum=0.0)
        require_integer("next_id", self.next_id, minimum=0)
        require_integer("next_household", self.next_household, minimum=0)
        if self.people and self.next_id <= max(self.people):
            raise ValueError("next_id must exceed all allocated person IDs")
        if self.households and self.next_household <= max(self.households):
            raise ValueError("next_household must exceed all allocated household IDs")
        return True

    def decay_overflow(self, spoilage_rate):
        """Decay the inaccessible overflow stock and return the amount spoiled."""
        rate = require_number("spoilage_rate", spoilage_rate, minimum=0.0, maximum=1.0)
        spoiled = self.overflow_stock * rate
        self.overflow_stock -= spoiled
        self.overflow_spoiled_total += spoiled
        return spoiled

    def _return_extinct_reserves(self):
        """Remove extinct households and account for every remaining store.

        Reserves go first to surviving households in the same camp, then to
        surviving households elsewhere. If no household survives, reserves
        remain in commons_store. That ledger is deliberately not allocated to
        regulator-created households.
        """
        extinct = [hid for hid, h in self.households.items() if not h["members"]]
        by_camp = {}
        for hid in extinct:
            household = self.households.pop(hid)
            amount = float(household["store"])
            if amount < -1e-12:
                raise ValueError("Household custodial store cannot be negative.")
            by_camp[household["camp"]] = by_camp.get(household["camp"], 0.0) + max(0.0, amount)

        for camp_id, amount in by_camp.items():
            if amount <= 0.0:
                continue
            recipients = [(hid, h) for hid, h in self.households.items()
                          if h["camp"] == camp_id and h["members"]]
            if not recipients:
                recipients = [(hid, h) for hid, h in self.households.items()
                              if h["members"]]

            if not recipients:
                self.commons_store += amount
                continue

            total_members = sum(len(h["members"]) for _, h in recipients)
            if total_members <= 0:
                self.commons_store += amount
                continue
            allocated = 0.0
            for index, (hid, household) in enumerate(recipients):
                if index == len(recipients) - 1:
                    share = amount - allocated
                else:
                    share = amount * len(household["members"]) / total_members
                    allocated += share
                household["store"] += share

    def update_demography(self):
        cfg, rng = self.cfg, self.rng
        population_before = len(self.people)
        households_before = len(self.households)
        deaths, births = [], []
        for pid, person in list(self.people.items()):
            person["age"] += 1
            age = person["age"]
            mortality = cfg.annual_mortality
            if age > 60:
                mortality += min(0.18, (age - 60) * 0.008)
            if age < 3:
                mortality += 0.015
            if rng.random() < mortality:
                deaths.append(pid)
            elif 18 <= age <= 42 and rng.random() < cfg.annual_birth_probability:
                births.append(pid)

        for pid in deaths:
            person = self.people.pop(pid)
            hid = person["household"]
            if hid in self.households and pid in self.households[hid]["members"]:
                self.households[hid]["members"].remove(pid)

        for parent_id in births:
            if parent_id in self.people:
                hid = self.people[parent_id]["household"]
                members = self.households[hid]["members"]
                mean_skill = np.mean([self.people[x]["skill"] for x in members])
                cultural_skill = (cfg.cultural_skill_transmission * mean_skill +
                                  (1 - cfg.cultural_skill_transmission))
                noise = rng.lognormal(-0.5 * cfg.skill_variation**2,
                                      cfg.skill_variation)
                self._new_person(hid, 0, max(0.4, cultural_skill * noise))

        # Reconcile stale household member IDs before reserve accounting. This
        # is a defensive repair for corrupted/incomplete state, not a normal
        # demographic transition; valid model state is unchanged.
        if type(self.people) is not dict:
            for household in self.households.values():
                household["members"] = [
                    pid for pid in household["members"] if pid in self.people
                ]

        population_after_natural = len(self.people)
        self._return_extinct_reserves()
        households_after_natural = len(self.households)

        # Artificial population regulator, retained for controlled experiments.
        # It is a numerical stabiliser, not a realistic demographic mechanism.
        regulator_additions = 0
        regulator_households_created = 0
        while len(self.people) < cfg.target_population:
            if not self.households:
                hid = self._new_household()
                regulator_households_created += 1
            else:
                hid = int(rng.choice(list(self.households.keys())))
            self._new_person(hid, 0, None)
            regulator_additions += 1

        regulator_removals = 0
        if len(self.people) > cfg.target_population:
            excess = len(self.people) - cfg.target_population
            for pid in rng.choice(list(self.people.keys()), size=excess, replace=False):
                person = self.people.pop(int(pid))
                self.households[person["household"]]["members"].remove(int(pid))
            regulator_removals = excess

        households_before_regulator_cleanup = len(self.households)
        self._return_extinct_reserves()
        households_after = len(self.households)

        # These diagnostics describe this transition only. The annual economic
        # outcomes already recorded by run_one remain pre-demographic-update.
        return {
            "demographic_population_before": population_before,
            "demographic_natural_births": len(births),
            "demographic_natural_deaths": len(deaths),
            "demographic_population_after_natural": population_after_natural,
            "demographic_regulator_additions": regulator_additions,
            "demographic_regulator_removals": regulator_removals,
            "demographic_regulator_net_change": regulator_additions - regulator_removals,
            "demographic_population_after": len(self.people),
            "demographic_households_before": households_before,
            "demographic_household_extinctions_natural": households_before - households_after_natural,
            "demographic_households_after_natural": households_after_natural,
            "demographic_regulator_households_created": regulator_households_created,
            "demographic_household_extinctions_regulator": (
                households_before_regulator_cleanup - households_after
            ),
            "demographic_households_after": households_after,
        }


def assign_camps(pop, cfg, rng):
    validate_config(cfg)
    if not isinstance(pop, Population) or pop.cfg is not cfg:
        raise ValueError("pop must be a Population created with cfg")
    if not isinstance(rng, np.random.Generator):
        raise ValueError("rng must be a numpy.random.Generator")
    hids = list(pop.households.keys())
    rng.shuffle(hids)
    camps = np.array_split(np.array(hids, dtype=int), min(cfg.camps, max(1, len(hids))))
    for ci, group in enumerate(camps):
        for hid in group:
            pop.households[int(hid)]["camp"] = ci
    return [list(map(int, group)) for group in camps]


def season_supply(cfg, rng):
    validate_config(cfg)
    if not isinstance(rng, np.random.Generator):
        raise ValueError("rng must be a numpy.random.Generator")
    vol = 0.05 + (1 - cfg.predictability) * 0.55
    shock = rng.lognormal(-0.5 * vol**2, vol)
    return cfg.resource_abundance * shock


def reserve_distribution_metrics(pop):
    """Return distinct household- and person-level reserve inequality measures.

    Person-level values assign each household member that household's
    end-of-year reserve per member. Household-total values measure the
    concentration of total custodial reserves across households. These are
    separate descriptive measures, not interchangeable wealth measures.
    """
    household_per_capita = []
    household_totals = []
    person_per_capita = []
    for household in pop.households.values():
        members = household["members"]
        if not members:
            continue
        total = float(household["store"])
        per_capita = total / len(members)
        household_per_capita.append(per_capita)
        household_totals.append(total)
        person_per_capita.extend([per_capita] * len(members))

    population = pop.population_size()
    return {
        "household_reserve_gini": gini(household_per_capita),
        "person_reserve_gini": gini(person_per_capita),
        "household_total_reserve_gini": gini(household_totals),
        "top_10pct_reserve_share": top_share(household_per_capita, 0.10),
        "person_top_10pct_reserve_share": top_share(person_per_capita, 0.10),
        "household_total_top_10pct_reserve_share": top_share(household_totals, 0.10),
        "mean_reserve_per_person": (
            float(np.mean(household_per_capita)) if household_per_capita else 0.0
        ),
        "population_weighted_mean_reserve_per_person": (
            float(sum(household_totals) / population) if population else 0.0
        ),
    }


def run_one(cfg, seed):
    validate_config(cfg)
    require_integer("seed", seed, minimum=0)
    rng = np.random.default_rng(seed)
    pop = Population(cfg, rng)
    rows = []
    for year in range(1, cfg.years + 1):
        # Camp membership changes with mobility; households remain identifiable.
        if year == 1 or rng.random() < cfg.mobility:
            camps = assign_camps(pop, cfg, rng)

        yearly_sanctions = 0
        yearly_food_insecurity = []
        yearly_surplus = []
        for season in range(cfg.seasons_per_year):
            supply = season_supply(cfg, rng)
            camp_shocks = rng.lognormal(
                -0.5 * (cfg.concentration * 0.60)**2,
                cfg.concentration * 0.60, size=max(1, len(camps)))
            camp_shocks /= camp_shocks.mean()

            # Spoilage applies to stored food and the tracked overflow stock.
            # Overflow is not household-accessible; it records excess harvest
            # that exceeded storage capacity and decays over time.
            for h in pop.households.values():
                h["store"] *= (1.0 - cfg.spoilage_rate)
            pop.decay_overflow(cfg.spoilage_rate)

            for ci, hids in enumerate(camps):
                active = [hid for hid in hids if hid in pop.households and
                          len(pop.households[hid]["members"]) > 0]
                if not active:
                    continue
                # Total resource pool depends on camp size and local ecology.
                camp_people = sum(len(pop.households[hid]["members"]) for hid in active)
                local_pool = supply * camp_shocks[ci] * camp_people
                weights = []
                for hid in active:
                    members = pop.households[hid]["members"]
                    avg_skill = np.mean([pop.people[pid]["skill"] for pid in members])
                    effort = max(0.5, 1 + cfg.competitive_effort * (avg_skill - 1))
                    weights.append(avg_skill * len(members) * effort)
                weights = np.asarray(weights, dtype=float)
                weights = weights / weights.sum()
                harvests = local_pool * weights

                # Harvest first enters household custodial stores. Capacity is
                # temporary and scales with adult household size.
                for hid, harvest in zip(active, harvests):
                    adults = sum(pop.people[pid]["age"] >= 15
                                 for pid in pop.households[hid]["members"])
                    cap = cfg.storage_capacity_per_adult * max(1, adults)
                    h = pop.households[hid]
                    attempted_store = h["store"] + float(harvest)
                    accepted = min(cap, attempted_store)
                    overflow = max(0.0, attempted_store - cap)
                    h["store"] = accepted
                    pop.overflow_stock += overflow

                # Sharing: transfer a fraction of stores above immediate needs
                # to households below need, within each camp.
                needs = {hid: cfg.subsistence_need *
                         sum(pop.people[pid]["age"] >= 3
                             for pid in pop.households[hid]["members"])
                         for hid in active}
                total_need = sum(needs.values())
                if total_need <= 0:
                    continue
                available = {hid: pop.households[hid]["store"] for hid in active}
                donors = {hid: max(0.0, available[hid] - needs[hid])
                          for hid in active}
                deficits = {hid: max(0.0, needs[hid] - available[hid])
                            for hid in active}
                donor_total, deficit_total = sum(donors.values()), sum(deficits.values())
                transfer_fraction = cfg.cooperation
                transfer = min(donor_total * transfer_fraction, deficit_total)
                if donor_total > 0 and deficit_total > 0 and transfer > 0:
                    for hid in active:
                        give = transfer * donors[hid] / donor_total
                        pop.households[hid]["store"] -= give
                    for hid in active:
                        receive = transfer * deficits[hid] / deficit_total
                        pop.households[hid]["store"] += receive

                # Social sanction: if a household hoards above threshold while
                # another camp household remains below subsistence, part of
                # the excess is compulsorily returned to the camp pool.
                deficits_now = {hid: max(0.0, needs[hid] -
                                         pop.households[hid]["store"])
                                for hid in active}
                if sum(deficits_now.values()) > 1e-9 and cfg.sanction_strength > 0:
                    hoarders = {}
                    for hid in active:
                        adults = max(1, sum(pop.people[pid]["age"] >= 15
                                            for pid in pop.households[hid]["members"]))
                        threshold = cfg.hoarding_threshold * adults
                        excess = max(0.0, pop.households[hid]["store"] - threshold)
                        hoarders[hid] = excess
                    sanction_pool = min(cfg.sanction_strength * sum(hoarders.values()),
                                        sum(deficits_now.values()))
                    if sanction_pool > 0:
                        yearly_sanctions += 1
                        for hid in active:
                            pop.households[hid]["store"] -= (
                                sanction_pool * hoarders[hid] /
                                max(1e-12, sum(hoarders.values())))
                        total_def = sum(deficits_now.values())
                        for hid in active:
                            pop.households[hid]["store"] += (
                                sanction_pool * deficits_now[hid] / total_def)

                # Consumption. Remaining food becomes household custodial reserve.
                for hid in active:
                    h = pop.households[hid]
                    need = needs[hid]
                    consumed = min(h["store"], need)
                    h["store"] -= consumed
                    shortfall = max(0.0, need - consumed)
                    people_count = max(1, sum(pop.people[pid]["age"] >= 3
                                              for pid in h["members"]))
                    yearly_food_insecurity.extend([1.0 if shortfall > 1e-9 else 0.0]
                                                  * people_count)
                    yearly_surplus.append(h["store"] / people_count)

        # Reserve inequality is reported at distinct household and person units.
        # The legacy household metrics retain their original definitions.
        reserve_metrics = reserve_distribution_metrics(pop)
        rows.append({
            "run_seed": seed, "year": year,
            "population": pop.population_size(),
            "households": len(pop.households),
            **reserve_metrics,
            "food_insecurity_rate": float(np.mean(yearly_food_insecurity)) if yearly_food_insecurity else 0,
            "mean_post_consumption_reserve_per_person": float(np.mean(yearly_surplus)) if yearly_surplus else 0,
            "sanction_events": yearly_sanctions,
            "mean_age": float(np.mean([p["age"] for p in pop.people.values()])) if pop.people else 0,
            "private_land_ownership": 0,
            "wealth_inheritance": 0,
            "overflow_stock": float(pop.overflow_stock),
            "overflow_added_cumulative": float(pop.overflow_stock + pop.overflow_spoiled_total),
            "overflow_spoiled_cumulative": float(pop.overflow_spoiled_total)
        })
        # Demographic update follows the year's economic measurements.
        # Existing annual outcomes remain pre-update; these added fields describe
        # the transition that takes the population into the following year.
        demographic_flows = pop.update_demography()
        # Test doubles and compatible Population subclasses may retain the
        # historical no-return contract; only attach diagnostics when supplied.
        if demographic_flows is not None:
            rows[-1].update(demographic_flows)
        # Refresh camp assignment after household extinctions/new households.
        camps = assign_camps(pop, cfg, rng)
    return pd.DataFrame(rows)


def top_share(values, fraction):
    fraction = require_number("fraction", fraction, minimum=0.0, maximum=1.0)
    raw = np.asarray(values)
    if raw.ndim != 1 or not np.issubdtype(raw.dtype, np.number):
        raise ValueError("values must be a one-dimensional numeric sequence")
    if not np.isfinite(raw).all() or (raw < 0).any():
        raise ValueError("values must be finite and non-negative")
    x = np.sort(np.asarray(raw, dtype=float))
    if len(x) == 0 or x.sum() <= 1e-12:
        return 0.0
    n = max(1, int(np.ceil(len(x) * fraction)))
    return float(x[-n:].sum() / x.sum())


def run_experiment(cfg):
    validate_config(cfg)
    return pd.concat([run_one(cfg, cfg.seed + i * 7919)
                      for i in range(cfg.runs)], ignore_index=True)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--runs", type=int, default=30)
    parser.add_argument("--years", type=int, default=100)
    parser.add_argument("--population", type=int, default=200)
    parser.add_argument("--output", type=str, default="social_dynamics_v2_0_4_results")
    args = parser.parse_args()
    if args.runs < 1 or args.years < 1 or args.population < 1:
        parser.error("runs, years, and population must all be >= 1")
    households = min(args.population, max(1, min(40, args.population // 5)))
    camps = min(households, max(1, min(10, households // 2)))
    cfg = Config(runs=args.runs, years=args.years, population=args.population,
                 households=households, camps=camps,
                 target_population=args.population)
    out = Path(args.output)
    out.mkdir(parents=True, exist_ok=True)
    df = run_experiment(cfg)
    summary = df.groupby("year").agg(
        household_reserve_gini=("household_reserve_gini", "mean"),
        top_10pct_reserve_share=("top_10pct_reserve_share", "mean"),
        food_insecurity_rate=("food_insecurity_rate", "mean"),
        mean_reserve_per_person=("mean_reserve_per_person", "mean"),
        population=("population", "mean"),
        sanction_events=("sanction_events", "mean")
    ).reset_index()
    df.to_csv(out / "annual_results.csv", index=False)
    summary.to_csv(out / "annual_summary.csv", index=False)

    fig, ax = plt.subplots(figsize=(9, 5))
    ax.plot(summary.year, summary.household_reserve_gini,
            label="Household reserve Gini")
    ax.plot(summary.year, summary.top_10pct_reserve_share,
            label="Top 10% share of reserves")
    ax.set(xlabel="Year", ylabel="Inequality / concentration",
           title="V2: household reserve inequality over time")
    ax.set_ylim(0, 1)
    ax.legend()
    fig.tight_layout()
    fig.savefig(out / "v2_inequality.png", dpi=160)
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(9, 5))
    ax.plot(summary.year, summary.food_insecurity_rate,
            label="People below subsistence need")
    ax.set(xlabel="Year", ylabel="Population proportion",
           title="V2: food insecurity over time")
    ax.set_ylim(0, 1)
    ax.legend()
    fig.tight_layout()
    fig.savefig(out / "v2_food_security.png", dpi=160)
    plt.close(fig)

    print("Configuration:", cfg)
    print("\nMean across all runs and years:")
    print(df[["household_reserve_gini", "top_10pct_reserve_share",
              "food_insecurity_rate", "mean_reserve_per_person",
              "sanction_events", "population"]].mean().round(4).to_string())
    print("\nFiles written to:", out.resolve())


if __name__ == "__main__":
    main()
