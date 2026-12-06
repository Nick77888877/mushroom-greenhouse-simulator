"""Integrační testy simulace skleníku, růstu hub a vizualizace."""

import unittest
from src.environment import EnvironmentState
from src.greenhouse import Greenhouse
from src.mushrooms import Champignon, OysterMushroom, Shiitake
from src.visualizer import render_greenhouse_status, render_history_table


class TestGreenhouseSimulation(unittest.TestCase):
    """Testuje běh simulace po časových krocích a vliv prostředí na úrodu."""

    def test_greenhouse_regulates_towards_target_conditions(self) -> None:
        oyster = OysterMushroom()
        greenhouse = Greenhouse(
            mushroom=oyster,
            num_beds=2,
            initial_env=EnvironmentState(temperature=10.0, humidity=40.0, light=50.0),
            seed=123,
        )
        greenhouse.run(steps=15, ambient_temp=12.0, ambient_humidity=45.0, ambient_light=100.0)

        opt = oyster.optimal_conditions
        self.assertAlmostEqual(greenhouse.environment.temperature, opt.temperature, delta=1.5)
        self.assertAlmostEqual(greenhouse.environment.humidity, opt.humidity, delta=3.5)
        self.assertAlmostEqual(greenhouse.environment.light, opt.light, delta=50.0)
        self.assertEqual(len(greenhouse.history), 15)

    def test_unsuitable_conditions_reduce_health_and_yield(self) -> None:
        # Skleník bez regulátorů v nevhodném prostředí musí mít nižší zdraví a výnos
        regulated = Greenhouse(mushroom=Shiitake(), num_beds=1, seed=1)
        unregulated = Greenhouse(
            mushroom=Shiitake(),
            num_beds=1,
            initial_env=EnvironmentState(temperature=35.0, humidity=20.0, light=2000.0),
            regulators=[],
            seed=1,
        )

        regulated.run(steps=20, ambient_temp=18.0, ambient_humidity=60.0, ambient_light=200.0)
        unregulated.run(steps=20, ambient_temp=35.0, ambient_humidity=20.0, ambient_light=2000.0)

        self.assertGreater(regulated.beds[0].health, unregulated.beds[0].health)
        self.assertGreater(regulated.total_estimated_yield_kg, unregulated.total_estimated_yield_kg)

    def test_select_mushroom_resets_beds(self) -> None:
        greenhouse = Greenhouse(mushroom=OysterMushroom(), num_beds=2)
        greenhouse.run(steps=5)
        self.assertGreater(greenhouse.beds[0].growth_progress, 0.0)

        greenhouse.select_mushroom(Champignon())
        self.assertIsInstance(greenhouse.mushroom, Champignon)
        self.assertEqual(greenhouse.beds[0].growth_progress, 0.0)

    def test_visualizer_renders_status_and_table(self) -> None:
        greenhouse = Greenhouse(mushroom=OysterMushroom(), num_beds=1)
        greenhouse.run(steps=3)

        status_text = render_greenhouse_status(greenhouse)
        table_text = render_history_table(greenhouse.history)

        self.assertIn("HLÍVA ÚSTŘIČNÁ", status_text)
        self.assertIn("Záhon #1", status_text)
        self.assertIn("Krok", table_text)


if __name__ == "__main__":
    unittest.main()
