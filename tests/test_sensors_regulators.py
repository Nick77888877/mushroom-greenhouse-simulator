"""Jednotkové testy pro senzory a polymorfní regulační zařízení."""

import unittest
from src.environment import EnvironmentState, OptimalConditions
from src.regulators import Cooler, GrowLight, Heater, Humidifier, Regulator
from src.sensors import HumiditySensor, LightSensor, Sensor, TemperatureSensor


class TestSensorsAndRegulators(unittest.TestCase):
    """Testuje čtení senzorů a polymorfní chování regulátorů."""

    def test_sensors_read_exact_values_without_noise(self) -> None:
        env = EnvironmentState(temperature=21.5, humidity=78.0, light=450.0)
        sensors: list[Sensor] = [
            TemperatureSensor(noise_std=0.0),
            HumiditySensor(noise_std=0.0),
            LightSensor(noise_std=0.0),
        ]
        readings = [s.read(env) for s in sensors]
        self.assertEqual(readings, [21.5, 78.0, 450.0])

    def test_heater_warms_cold_environment(self) -> None:
        env = EnvironmentState(temperature=12.0, humidity=80.0, light=400.0)
        target = OptimalConditions(temperature=20.0, humidity=80.0, light=400.0)
        heater = Heater()

        heater.regulate(env, target)
        self.assertTrue(heater.is_active)
        self.assertGreater(env.temperature, 12.0)

    def test_cooler_cools_hot_environment(self) -> None:
        env = EnvironmentState(temperature=28.0, humidity=80.0, light=400.0)
        target = OptimalConditions(temperature=18.0, humidity=80.0, light=400.0)
        cooler = Cooler()

        cooler.regulate(env, target)
        self.assertTrue(cooler.is_active)
        self.assertLess(env.temperature, 28.0)

    def test_humidifier_increases_humidity(self) -> None:
        env = EnvironmentState(temperature=18.0, humidity=50.0, light=400.0)
        target = OptimalConditions(temperature=18.0, humidity=85.0, light=400.0)
        humidifier = Humidifier()

        humidifier.regulate(env, target)
        self.assertTrue(humidifier.is_active)
        self.assertGreater(env.humidity, 50.0)

    def test_grow_light_polymorphism_up_and_down(self) -> None:
        target = OptimalConditions(temperature=18.0, humidity=85.0, light=500.0)
        light_reg: Regulator = GrowLight()

        dark_env = EnvironmentState(temperature=18.0, humidity=85.0, light=100.0)
        light_reg.regulate(dark_env, target)
        self.assertTrue(light_reg.is_active)
        self.assertGreater(dark_env.light, 100.0)

        bright_env = EnvironmentState(temperature=18.0, humidity=85.0, light=1200.0)
        light_reg.regulate(bright_env, target)
        self.assertTrue(light_reg.is_active)
        self.assertLess(bright_env.light, 1200.0)


if __name__ == "__main__":
    unittest.main()
