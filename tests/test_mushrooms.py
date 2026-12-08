

import unittest
from src.environment import EnvironmentState
from src.mushrooms import (
    Champignon,
    LionsMane,
    Mushroom,
    OysterMushroom,
    Shiitake,
    get_available_species,
)


class TestMushrooms(unittest.TestCase): #Testuje abstrakci, dědičnost a vyhodnocení podmínek u hub

    def test_mushroom_is_abstract(self) -> None:
        with self.assertRaises(TypeError): # overuje ze kod vyhodi ocekovanou chybu (tady jde o to ze bych nemel byt schopen vytvorit mushroom naprimo)
            Mushroom("Test", "Testus", 1.0, 1.0)  # type: ignore[abstract]

    def test_all_species_inherit_from_mushroom(self) -> None:
        species = get_available_species().values()
        self.assertEqual(len(list(species)), 4)
        for mushroom in species:
            self.assertIsInstance(mushroom, Mushroom)
            self.assertTrue(mushroom.get_cultivation_tip()) # kontroluje zda li vyraz pravdivy

    def test_optimal_environment_returns_perfect_score(self) -> None:
        for mushroom in (OysterMushroom(), Shiitake(), Champignon(), LionsMane()):
            opt = mushroom.optimal_conditions
            env = EnvironmentState(
                temperature=opt.temperature,
                humidity=opt.humidity,
                light=opt.light,
            )
            self.assertEqual(mushroom.evaluate_environment(env), 1.0)

    def test_extreme_environment_reduces_score(self) -> None:
        shiitake = Shiitake()
        bad_env = EnvironmentState(temperature=42.0, humidity=15.0, light=3000.0)
        self.assertLess(shiitake.evaluate_environment(bad_env), 0.2) # mensi nez ocekovana

    def test_growth_stages(self) -> None:
        oyster = OysterMushroom()
        self.assertEqual(oyster.get_growth_stage(10.0), "Prorůstání mycelia")
        self.assertEqual(oyster.get_growth_stage(50.0), "Růst plodnic")
        self.assertEqual(oyster.get_growth_stage(100.0), "Připraveno ke sklizni")


if __name__ == "__main__":
    unittest.main()
