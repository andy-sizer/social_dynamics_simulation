"""Deterministic tests for V2.0.3 model extinct-household reserve accounting."""

import unittest

import numpy as np

from social_dynamics_simulation.legacy.v2.social_dynamics import Config, Population


def make_population(population=4, households=4):
    cfg = Config(
        population=population,
        households=households,
        target_population=population,
        annual_mortality=0.0,
        annual_birth_probability=0.0,
    )
    return Population(cfg, np.random.default_rng(123))


class ExtinctReserveAccountingTests(unittest.TestCase):
    def total_accounted(self, pop):
        return (
            sum(float(h["store"]) for h in pop.households.values()) + pop.commons_store
        )

    def test_one_household_extinct_distributes_within_same_camp(self):
        pop = make_population()
        hids = list(pop.households)
        pop.households[hids[0]]["store"] = 12.0
        pop.households[hids[0]]["members"].clear()
        pop.households[hids[1]]["camp"] = 0
        pop.households[hids[2]]["camp"] = 1
        pop.households[hids[3]]["camp"] = 1
        pop._return_extinct_reserves()
        self.assertNotIn(hids[0], pop.households)
        self.assertAlmostEqual(pop.households[hids[1]]["store"], 12.0)
        self.assertAlmostEqual(pop.households[hids[2]]["store"], 0.0)
        self.assertAlmostEqual(self.total_accounted(pop), 12.0)

    def test_entire_camp_extinct_distributes_to_other_camp(self):
        pop = make_population()
        hids = list(pop.households)
        pop.households[hids[0]]["camp"] = 0
        pop.households[hids[1]]["camp"] = 0
        pop.households[hids[2]]["camp"] = 1
        pop.households[hids[3]]["camp"] = 1
        pop.households[hids[0]]["store"] = 3.0
        pop.households[hids[1]]["store"] = 9.0
        pop.households[hids[0]]["members"].clear()
        pop.households[hids[1]]["members"].clear()
        pop._return_extinct_reserves()
        self.assertAlmostEqual(pop.households[hids[2]]["store"], 6.0)
        self.assertAlmostEqual(pop.households[hids[3]]["store"], 6.0)
        self.assertAlmostEqual(self.total_accounted(pop), 12.0)

    def test_all_households_extinct_reserves_enter_commons_ledger(self):
        pop = make_population()
        for i, h in enumerate(pop.households.values(), 1):
            h["store"] = float(i)
            h["members"].clear()
        pop._return_extinct_reserves()
        self.assertEqual(pop.households, {})
        self.assertAlmostEqual(pop.commons_store, 10.0)
        self.assertAlmostEqual(self.total_accounted(pop), 10.0)

    def test_population_regeneration_does_not_allocate_commons_ledger(self):
        cfg = Config(
            population=2,
            households=2,
            target_population=2,
            annual_mortality=1.0,
            annual_birth_probability=0.0,
        )
        pop = Population(cfg, np.random.default_rng(7))
        for i, h in enumerate(pop.households.values(), 1):
            h["store"] = float(i * 5)
        # All original members die; regulator recreates people in a new household.
        pop.update_demography()
        self.assertEqual(pop.population_size(), 2)
        self.assertEqual(len(pop.households), 1)
        self.assertAlmostEqual(pop.commons_store, 15.0)
        self.assertAlmostEqual(sum(h["store"] for h in pop.households.values()), 0.0)
        self.assertAlmostEqual(self.total_accounted(pop), 15.0)

    def test_repeated_extinctions_do_not_lose_or_double_count_reserves(self):
        pop = make_population()
        hids = list(pop.households)
        pop.households[hids[0]]["store"] = 2.25
        pop.households[hids[1]]["store"] = 3.75
        pop.households[hids[0]]["members"].clear()
        pop._return_extinct_reserves()
        self.assertAlmostEqual(self.total_accounted(pop), 6.0)
        # Extinguish all remaining households; their stores join the ledger.
        for h in pop.households.values():
            h["members"].clear()
        pop._return_extinct_reserves()
        self.assertAlmostEqual(self.total_accounted(pop), 6.0)
        self.assertAlmostEqual(pop.commons_store, 6.0)
        pop._return_extinct_reserves()  # idempotent when no extinct households remain
        self.assertAlmostEqual(pop.commons_store, 6.0)

    def test_zero_reserve_extinction_is_safe(self):
        pop = make_population()
        for h in pop.households.values():
            h["members"].clear()
            h["store"] = 0.0
        pop._return_extinct_reserves()
        self.assertEqual(pop.commons_store, 0.0)
        self.assertEqual(pop.households, {})

    def test_floating_point_allocation_conserves_reserves(self):
        pop = make_population()
        hids = list(pop.households)
        pop.households[hids[0]]["store"] = 0.1
        pop.households[hids[1]]["store"] = 0.2
        pop.households[hids[0]]["members"].clear()
        pop.households[hids[1]]["members"].clear()
        before = 0.3
        pop._return_extinct_reserves()
        self.assertAlmostEqual(self.total_accounted(pop), before, places=12)
        self.assertTrue(all(h["store"] >= 0 for h in pop.households.values()))
        self.assertGreaterEqual(pop.commons_store, 0.0)


if __name__ == "__main__":
    unittest.main()
