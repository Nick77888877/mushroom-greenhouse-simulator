"""Abstraktní a konkrétní třídy senzorů pro měření prostředí ve skleníku."""

from abc import ABC, abstractmethod
import random
from src.environment import EnvironmentState


class Sensor(ABC):
    """Abstraktní základní třída pro senzory prostředí.

    Každý senzor měří jednu fyzikální veličinu ze stavu prostředí
    a uchovává poslední naměřenou hodnotu.
    """

    def __init__(self, name: str, unit: str, noise_std: float = 0.0) -> None:
        self._name = name
        self._unit = unit
        self._noise_std = noise_std
        self._last_reading: float | None = None

    @property
    def name(self) -> str:
        """Název senzoru."""
        return self._name

    @property
    def unit(self) -> str:
        """Fyzikální jednotka měřené veličiny."""
        return self._unit

    @property
    def last_reading(self) -> float | None:
        """Poslední naměřená hodnota senzoru."""
        return self._last_reading

    @abstractmethod
    def _extract_value(self, env: EnvironmentState) -> float:
        """Vrátí přesnou hodnotu měřené veličiny ze stavu prostředí."""

    def read(self, env: EnvironmentState, rng: random.Random | None = None) -> float:
        """Provede měření veličiny (volitelně s realistickým šumem senzoru)."""
        raw_value = self._extract_value(env)
        if self._noise_std > 0.0:
            generator = rng or random
            raw_value += generator.gauss(0.0, self._noise_std)
        self._last_reading = round(raw_value, 2)
        return self._last_reading


class TemperatureSensor(Sensor):
    """Senzor teploty vzduchu ve °C."""

    def __init__(self, noise_std: float = 0.1) -> None:
        super().__init__(name="Teploměr", unit="°C", noise_std=noise_std)

    def _extract_value(self, env: EnvironmentState) -> float:
        return env.temperature


class HumiditySensor(Sensor):
    """Senzor relativní vlhkosti vzduchu v %."""

    def __init__(self, noise_std: float = 0.3) -> None:
        super().__init__(name="Vlhkoměr", unit="%", noise_std=noise_std)

    def _extract_value(self, env: EnvironmentState) -> float:
        return env.humidity


class LightSensor(Sensor):
    """Senzor intenzity osvětlení v luxech."""

    def __init__(self, noise_std: float = 5.0) -> None:
        super().__init__(name="Luxmetr", unit="lx", noise_std=noise_std)

    def _extract_value(self, env: EnvironmentState) -> float:
        return env.light
