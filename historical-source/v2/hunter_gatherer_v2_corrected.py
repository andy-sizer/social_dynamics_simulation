"""
From Hunter-Gatherers to Capitalism — Version 2 (corrected)

Persistent individuals and households, seasonal food storage, demographic turnover,
camp mobility, sharing and a stylised anti-hoarding sanction.

This remains a stylised experimental model, not a reconstruction or prediction.
Household food reserves are custodial subsistence stores, not alienable private
property. They are not inherited as private wealth. On household extinction,
remaining stores are returned to surviving households through a commons allocation.
If no household survives, the reserves are held in an explicit commons account.

Important limitations:
- Population is numerically regulated to target_population after each year.
- Camp mobility is a household-level annual reassignment probability.
- Skill transmission is cultural and stylised, not a genetic inheritance model.
- Inequality statistics describe household custodial food reserves per member,
  not total wealth, land, status, political power or lifetime resources.
- Food supply and subsistence units are stylised and require empirical calibration.
"""

from __future__ import annotations

import argparse
from dataclasses import asdict, dataclass, replace
from pathlib import Path
import json
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt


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

    def validate(self):
        if self.population < 1 or self.target_population < 1:
            raise ValueError("population and target_population must be at least 1")
        if self.households < 1 or self.households > self.population:
            raise ValueError("households must be between 1 and population")
        if self.camps < 1 or self.camps > self.households:
            raise ValueError("camps must be between 1 and households")
        if self.years < 1 or self.seasons_per_year < 1 or self.runs < 1:
            raise ValueError("years, seasons_per_year and runs must be positive")
        for name in ("predictability", "mobility", "cooperation",
                     "sanction_strength", "spoilage_rate",
                     "cultural_skill_transmission", "annual_mortality",
                     "annual_birth_probability"):
            value = getattr(self, name)
            if not 0 <= value <= 1:
                raise ValueError(f"{name} must be between 0 and 1")
        for name in ("resource_abundance", "concentration", "hoarding_threshold",
                     "storage_capacity_per_adult", "skill_variation",
                     "competitive_effort", "subsistence_need"):
            if getattr(self, name) < 0:
                raise ValueError(f"{name} must be non-negative")
        return self


def gini(values):
    x = np.asarray(values, dtype=float)
    if x.ndim != 1:
        raise ValueError("gini expects a one-dimensional sequence")
    if np.any(~np.isfinite(x)):
        raise ValueError("gini values must be finite")
    x = np.clip(x, 0, None)
    if len(x) == 0 or x.sum() <= 1e-12:
        return 0.0
    x = np.sort(x)
    n = len(x)
    result = (2 * np.sum(np.arange(1, n + 1) * x) /
              (n * x.sum())) - (n + 1) / n
    return float(np.clip(result, 0.0, 1.0))


def top_share(values, fraction):
    if not 0 < fraction <= 1:
        raise ValueError("fraction must be in (0, 1]")
    x = np.asarray(values, dtype=float)
    if x.ndim != 1 or np.any(~np.isfinite(x)):
        raise ValueError("top_share expects finite one-dimensional values")
    x = np.sort(np.clip(x, 0, None))
    if len(x) == 0 or x.sum() <= 1e-12:
        return 0.0
    n = max(1, int(np.ceil(len(x) * fraction)))
    return float(np.clip(x[-n:].sum() / x.sum(), 0.0, 1.0))


class Population:
    def __init__(self, cfg, rng):
        self.cfg = cfg
        self.rng = rng
        self.next_id = 0
        self.next_household = 0
        self.people = {}
        self.households = {}
        self.commons_store = 0.0
        sizes = np.full(cfg.households, cfg.population // cfg.households)
        sizes[:cfg.population % cfg.households] += 1
        for size in sizes:
            hid = self._new_household()
            for _ in range(int(size)):
                self._new_person(hid, age=int(rng.integers(18, 55)), skill=None)

    def _new_household(self):
        hid = self.next_household
        self.next_household += 1
        self.households[hid] = {"members": [], "store": 0.0, "camp": 0}
        return hid

    def _new_person(self, hid, age, skill):
        pid = self.next_id
        self.next_id += 1
        if skill is None:
            skill = float(self.rng.lognormal(
                -0.5 * self.cfg.skill_variation**2,
                self.cfg.skill_variation))
        self.people[pid] = {
            "age": int(age), "household": hid, "skill": float(skill)}
        self.households[hid]["members"].append(pid)
        return pid

    def population_size(self):
        return len(self.people)

    def _return_extinct_households(self):
        """Return extinct household stores to living households or commons ledger."""
        extinct = [hid for hid, h in self.households.items() if not h["members"]]
        by_camp = {}
        for hid in extinct:
            h = self.households.pop(hid)
            by_camp[h["camp"]] = by_camp.get(h["camp"], 0.0) + float(h["store"])

        for camp_id, amount in by_camp.items():
            if amount <= 0:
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
            for _, household in recipients:
                household["store"] += amount * len(household["members"]) / total_members

    def _distribute_commons_if_possible(self):
        """Allocate any unassigned commons reserve among living households."""
        if self.commons_store <= 0 or not self.households:
            return
        living = [(hid, h) for hid, h in self.households.items() if h["members"]]
        if not living:
            return
        total_members = sum(len(h["members"]) for _, h in living)
        amount = self.commons_store
        for _, household in living:
            household["store"] += amount * len(household["members"]) / total_members
        self.commons_store = 0.0

    def update_demography(self):
        cfg, rng = self.cfg, self.rng
        deaths, births = [], []
        for pid, person in list(self.people.items()):
            person["age"] += 1
            age = person["age"]
            mortality = cfg.annual_mortality
            if age > 60:
                mortality += min(0.18, (age - 60) * 0.008)
            if age < 3:
                mortality += 0.015
            if rng.random() < min(1.0, mortality):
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
                mean_skill = float(np.mean(
                    [self.people[x]["skill"] for x in members]))
                cultural_skill = (
                    cfg.cultural_skill_transmission * mean_skill +
                    (1 - cfg.cultural_skill_transmission))
                noise = rng.lognormal(
                    -0.5 * cfg.skill_variation**2, cfg.skill_variation)
                self._new_person(hid, 0, max(0.4, cultural_skill * noise))

        self._return_extinct_households()

        # Numerical population stabiliser, not a realistic demographic process.
        while len(self.people) < cfg.target_population:
            if not self.households:
                hid = self._new_household()
            else:
                hid = int(rng.choice(list(self.households.keys())))
            self._new_person(hid, 0, None)

        if len(self.people) > cfg.target_population:
            excess = len(self.people) - cfg.target_population
            for pid in rng.choice(
                    list(self.people.keys()), size=excess, replace=False):
                person = self.people.pop(int(pid))
                self.households[person["household"]]["members"].remove(int(pid))

        self._return_extinct_households()
        self._distribute_commons_if_possible()


def assign_camps(pop, cfg, rng):
    """Randomly reassign every living household to one of cfg.camps camps."""
    hids = [hid for hid, h in pop.households.items() if h["members"]]
    if not hids:
        return [[] for _ in range(cfg.camps)]
    rng.shuffle(hids)
    camp_count = min(cfg.camps, len(hids))
    groups = np.array_split(np.asarray(hids, dtype=int), camp_count)
    camps = [[] for _ in range(cfg.camps)]
    for ci, group in enumerate(groups):
        camps[ci] = [int(hid) for hid in group]
        for hid in group:
            pop.households[int(hid)]["camp"] = ci
    return camps


def reconcile_camps(pop, camps, cfg):
    """
    Preserve existing memberships when mobility does not trigger.
    Remove extinct IDs and place any new household in the least-populated camp.
    """
    result = [[] for _ in range(cfg.camps)]
    present = set()
    for ci in range(min(len(camps), cfg.camps)):
        for hid in camps[ci]:
            if hid in pop.households and pop.households[hid]["members"]:
                result[ci].append(int(hid))
                pop.households[hid]["camp"] = ci
                present.add(int(hid))

    for hid, household in pop.households.items():
        if not household["members"] or hid in present:
            continue
        camp_sizes = [
            sum(len(pop.households[x]["members"]) for x in group)
            for group in result
        ]
        ci = int(np.argmin(camp_sizes))
        result[ci].append(int(hid))
        household["camp"] = ci
    return result


def season_supply(cfg, rng):
    vol = 0.05 + (1 - cfg.predictability) * 0.55
    shock = rng.lognormal(-0.5 * vol**2, vol)
    return cfg.resource_abundance * shock


def run_one(cfg, seed):
    cfg.validate()
    rng = np.random.default_rng(seed)
    pop = Population(cfg, rng)
    camps = None
    rows = []

    for year in range(1, cfg.years + 1):
        if camps is None or rng.random() < cfg.mobility:
            camps = assign_camps(pop, cfg, rng)
        else:
            camps = reconcile_camps(pop, camps, cfg)

        # Annual mass balance, including household and communal opening reserves.
        opening_reserves = (
            sum(float(h["store"]) for h in pop.households.values()) +
            float(pop.commons_store))
        total_harvest = 0.0
        total_consumed = 0.0
        total_spoilage = 0.0
        total_overflow = 0.0
        yearly_sanctions = 0
        insecurity_person_seasons = 0
        observed_person_seasons = 0
        reserve_person_season_sum = 0.0
        reserve_person_season_n = 0

        for _season in range(cfg.seasons_per_year):
            supply = season_supply(cfg, rng)
            camp_people = [
                sum(len(pop.households[hid]["members"]) for hid in group
                    if hid in pop.households and pop.households[hid]["members"])
                for group in camps
            ]
            camp_shocks = rng.lognormal(
                -0.5 * (cfg.concentration * 0.60)**2,
                cfg.concentration * 0.60, size=len(camps))
            active_total = sum(camp_people)
            if active_total > 0:
                weighted_mean_shock = float(
                    np.average(camp_shocks, weights=np.asarray(camp_people)))
                if weighted_mean_shock > 0:
                    camp_shocks = camp_shocks / weighted_mean_shock

            for h in pop.households.values():
                spoiled = float(h["store"]) * cfg.spoilage_rate
                h["store"] -= spoiled
                total_spoilage += spoiled

            for ci, hids in enumerate(camps):
                active = [hid for hid in hids if hid in pop.households and
                          len(pop.households[hid]["members"]) > 0]
                if not active:
                    continue
                people_count = sum(
                    len(pop.households[hid]["members"]) for hid in active)
                local_pool = supply * camp_shocks[ci] * people_count
                total_harvest += local_pool
                weights = []
                for hid in active:
                    members = pop.households[hid]["members"]
                    avg_skill = np.mean(
                        [pop.people[pid]["skill"] for pid in members])
                    effort = max(0.5, 1 + cfg.competitive_effort * (avg_skill - 1))
                    weights.append(avg_skill * len(members) * effort)
                weights = np.asarray(weights, dtype=float)
                weights /= weights.sum()
                harvests = local_pool * weights

                for hid, harvest in zip(active, harvests):
                    adults = sum(
                        pop.people[pid]["age"] >= 15
                        for pid in pop.households[hid]["members"])
                    cap = cfg.storage_capacity_per_adult * max(1, adults)
                    h = pop.households[hid]
                    before = float(h["store"]) + float(harvest)
                    kept = min(cap, before)
                    total_overflow += max(0.0, before - kept)
                    h["store"] = kept

                needs = {
                    hid: cfg.subsistence_need * sum(
                        pop.people[pid]["age"] >= 3
                        for pid in pop.households[hid]["members"])
                    for hid in active
                }
                available = {hid: pop.households[hid]["store"] for hid in active}
                donors = {hid: max(0.0, available[hid] - needs[hid])
                          for hid in active}
                deficits = {hid: max(0.0, needs[hid] - available[hid])
                            for hid in active}
                donor_total = sum(donors.values())
                deficit_total = sum(deficits.values())
                transfer = min(donor_total * cfg.cooperation, deficit_total)

                if donor_total > 0 and deficit_total > 0 and transfer > 0:
                    for hid in active:
                        pop.households[hid]["store"] -= (
                            transfer * donors[hid] / donor_total)
                    for hid in active:
                        pop.households[hid]["store"] += (
                            transfer * deficits[hid] / deficit_total)

                deficits_now = {
                    hid: max(0.0, needs[hid] - pop.households[hid]["store"])
                    for hid in active
                }
                deficit_now_total = sum(deficits_now.values())
                hoarders = {}
                for hid in active:
                    adults = max(1, sum(
                        pop.people[pid]["age"] >= 15
                        for pid in pop.households[hid]["members"]))
                    threshold = cfg.hoarding_threshold * adults
                    # Protect each household's immediate subsistence requirement:
                    # sanctions may draw only on reserves above BOTH need and threshold.
                    protected_floor = max(threshold, needs[hid])
                    hoarders[hid] = max(
                        0.0, pop.households[hid]["store"] - protected_floor)

                hoarder_total = sum(hoarders.values())
                sanction_pool = min(
                    cfg.sanction_strength * hoarder_total, deficit_now_total)
                if deficit_now_total > 1e-9 and hoarder_total > 0 and sanction_pool > 0:
                    yearly_sanctions += 1
                    for hid in active:
                        if hoarder_total:
                            pop.households[hid]["store"] -= (
                                sanction_pool * hoarders[hid] / hoarder_total)
                    for hid in active:
                        pop.households[hid]["store"] += (
                            sanction_pool * deficits_now[hid] /
                            deficit_now_total)

                for hid in active:
                    h = pop.households[hid]
                    need = needs[hid]
                    consumed = min(float(h["store"]), need)
                    h["store"] -= consumed
                    total_consumed += consumed
                    shortfall = max(0.0, need - consumed)
                    eligible_people = sum(
                        pop.people[pid]["age"] >= 3 for pid in h["members"])
                    insecurity_person_seasons += (
                        eligible_people if shortfall > 1e-9 else 0)
                    observed_person_seasons += eligible_people
                    if eligible_people:
                        reserve_person_season_sum += (
                            h["store"] / eligible_people)
                        reserve_person_season_n += 1

        # Demography conserves stored food; extinct stores are reallocated or
        # recorded in the commons account. We report reserves after that update.
        pop.update_demography()
        camps = reconcile_camps(pop, camps, cfg)

        reserves_per_household_member = []
        total_reserves = 0.0
        for h in pop.households.values():
            if h["members"]:
                reserve_per_member = float(h["store"]) / len(h["members"])
                reserves_per_household_member.append(reserve_per_member)
                total_reserves += float(h["store"])

        closing_reserves = total_reserves + float(pop.commons_store)
        mass_balance_error = (
            opening_reserves + total_harvest - total_consumed -
            total_spoilage - total_overflow - closing_reserves
        )

        population_now = pop.population_size()
        rows.append({
            "run_seed": int(seed),
            "year": year,
            "population": population_now,
            "households": len(pop.households),
            "household_reserve_gini": gini(reserves_per_household_member),
            "mean_reserve_per_person": (
                total_reserves / population_now if population_now else 0.0),
            "top_10pct_reserve_share": top_share(
                reserves_per_household_member, 0.10),
            "food_insecurity_rate": (
                insecurity_person_seasons / observed_person_seasons
                if observed_person_seasons else 0.0),
            "mean_post_consumption_reserve_per_person": (
                reserve_person_season_sum / reserve_person_season_n
                if reserve_person_season_n else 0.0),
            "sanction_events": yearly_sanctions,
            "mean_age": (
                float(np.mean([p["age"] for p in pop.people.values()]))
                if pop.people else 0.0),
            "total_harvest": total_harvest,
            "food_consumed": total_consumed,
            "spoilage_loss": total_spoilage,
            "storage_overflow_loss": total_overflow,
            "closing_household_reserves": total_reserves,
            "closing_commons_store": float(pop.commons_store),
            "reserve_mass_balance_error": mass_balance_error,
            "private_land_ownership": 0,
            "wealth_inheritance": 0,
        })

    return pd.DataFrame(rows)


def run_experiment(cfg):
    cfg.validate()
    return pd.concat([
        run_one(cfg, cfg.seed + i * 7919) for i in range(cfg.runs)
    ], ignore_index=True)


def summarize_experiment(df):
    metric_cols = [
        "household_reserve_gini", "top_10pct_reserve_share",
        "food_insecurity_rate", "mean_reserve_per_person",
        "sanction_events", "total_harvest", "food_consumed",
        "spoilage_loss", "storage_overflow_loss",
        "reserve_mass_balance_error"
    ]
    grouped = df.groupby("year")[metric_cols].agg(["mean", "std"])
    grouped.columns = [
        f"{metric}_{stat}" for metric, stat in grouped.columns]
    grouped = grouped.reset_index()
    return grouped


def run_scenarios(base_cfg, scenarios, runs=None, years=None):
    outputs = []
    for name, overrides in scenarios.items():
        cfg = replace(base_cfg, **overrides)
        if runs is not None:
            cfg.runs = runs
        if years is not None:
            cfg.years = years
        cfg.validate()
        df = run_experiment(cfg)
        df.insert(0, "scenario", name)
        outputs.append(df)
    return pd.concat(outputs, ignore_index=True)


def write_outputs(df, outdir):
    out = Path(outdir)
    out.mkdir(parents=True, exist_ok=True)
    summary = summarize_experiment(df)
    df.to_csv(out / "annual_results.csv", index=False)
    summary.to_csv(out / "annual_summary.csv", index=False)

    fig, ax = plt.subplots(figsize=(9, 5))
    ax.plot(summary["year"], summary["household_reserve_gini_mean"],
            label="Household reserve Gini")
    ax.plot(summary["year"], summary["top_10pct_reserve_share_mean"],
            label="Top 10% household share of reserves")
    ax.set(xlabel="Year", ylabel="Inequality / concentration",
           title="V2 corrected: inequality in custodial food reserves")
    ax.set_ylim(0, 1)
    ax.legend()
    fig.tight_layout()
    fig.savefig(out / "v2_inequality.png", dpi=160)
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(9, 5))
    ax.plot(summary["year"], summary["food_insecurity_rate_mean"],
            label="Eligible people below subsistence")
    ax.set(xlabel="Year", ylabel="Person-season proportion",
           title="V2 corrected: food insecurity")
    ax.set_ylim(0, 1)
    ax.legend()
    fig.tight_layout()
    fig.savefig(out / "v2_food_security.png", dpi=160)
    plt.close(fig)

    return summary


def scenario_summary(df):
    # Average outcomes across each run first, avoiding treating yearly rows
    # from one simulation as independent replicates.
    run_means = df.groupby(["scenario", "run_seed"]).agg(
        household_reserve_gini=("household_reserve_gini", "mean"),
        top_10pct_reserve_share=("top_10pct_reserve_share", "mean"),
        food_insecurity_rate=("food_insecurity_rate", "mean"),
        mean_reserve_per_person=("mean_reserve_per_person", "mean"),
        sanction_events=("sanction_events", "mean"),
        storage_overflow_loss=("storage_overflow_loss", "mean"),
        reserve_mass_balance_error=("reserve_mass_balance_error", "mean")
    ).reset_index()
    rows = []
    for scenario, group in run_means.groupby("scenario"):
        row = {"scenario": scenario, "replicates": len(group)}
        for metric in [
            "household_reserve_gini", "top_10pct_reserve_share",
            "food_insecurity_rate", "mean_reserve_per_person",
            "sanction_events", "storage_overflow_loss",
            "reserve_mass_balance_error"
        ]:
            vals = group[metric].to_numpy(dtype=float)
            mean = float(np.mean(vals))
            sd = float(np.std(vals, ddof=1)) if len(vals) > 1 else 0.0
            se = sd / np.sqrt(len(vals)) if len(vals) else 0.0
            row[f"{metric}_mean"] = mean
            row[f"{metric}_sd"] = sd
            ci_low = mean - 1.96 * se
            ci_high = mean + 1.96 * se
            if metric in ("household_reserve_gini",
                          "top_10pct_reserve_share",
                          "food_insecurity_rate"):
                ci_low = max(0.0, ci_low)
                ci_high = min(1.0, ci_high)
            elif metric not in ("reserve_mass_balance_error",):
                ci_low = max(0.0, ci_low)
            row[f"{metric}_ci95_low"] = ci_low
            row[f"{metric}_ci95_high"] = ci_high
        rows.append(row)
    return pd.DataFrame(rows)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--runs", type=int, default=30)
    parser.add_argument("--years", type=int, default=100)
    parser.add_argument("--population", type=int, default=200)
    parser.add_argument("--output", type=str, default="hg_v2_corrected_results")
    args = parser.parse_args()

    households = max(1, min(40, args.population // 5))
    households = min(households, args.population)
    camps = max(1, min(10, households // 2))
    cfg = Config(
        runs=args.runs, years=args.years, population=args.population,
        target_population=args.population, households=households, camps=camps)
    cfg.validate()
    out = Path(args.output)
    out.mkdir(parents=True, exist_ok=True)
    df = run_experiment(cfg)
    summary = write_outputs(df, out)
    (out / "config.json").write_text(
        json.dumps(asdict(cfg), indent=2), encoding="utf-8")

    print("Configuration:", cfg)
    print("\nMean across all runs and years:")
    print(df[[
        "household_reserve_gini", "top_10pct_reserve_share",
        "food_insecurity_rate", "mean_reserve_per_person",
        "sanction_events", "storage_overflow_loss",
        "reserve_mass_balance_error", "population"
    ]].mean().round(6).to_string())
    print("\nFiles written to:", out.resolve())


if __name__ == "__main__":
    main()