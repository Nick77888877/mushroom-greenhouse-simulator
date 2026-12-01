"""Modul reprezentující prostředí skleníku a optimální podmínky pro růst hub."""

from dataclasses import dataclass
import random


@dataclass(frozen=True)
class OptimalConditions:
    """Neměnná datová třída definující optimální podmínky a tolerance pro druh houby."""

    temperature: float       # Optimální teplota ve °C
    humidity: float          # Optimální relativní vlhkost v %
    light: float             # Optimální intenzita osvětlení v luxech
    temp_tolerance: float = 2.5
    humidity_tolerance: float = 6.0
    light_tolerance: float = 150.0


@dataclass
class EnvironmentState:
    """Aktuální fyzikální stav prostředí uvnitř skleníku."""

    temperature: float = 20.0
    humidity: float = 60.0
    light: float = 200.0

    def __post_init__(self) -> None:
        self.clamp()

    def clamp(self) -> None:
        """Omezí hodnoty prostředí do fyzikálně smysluplných mezí."""
        self.temperature = max(-10.0, min(50.0, round(self.temperature, 2)))
        self.humidity = max(0.0, min(100.0, round(self.humidity, 2)))
        self.light = max(0.0, min(5000.0, round(self.light, 2)))

    def apply_natural_drift(
        self,
        ambient_temp: float = 15.0,
        ambient_humidity: float = 50.0,
        ambient_light: float = 100.0,
        rng: random.Random | None = None,
    ) -> None:
        """Simuluje přirozenou změnu prostředí (tepelné ztráty, odpařování, denní světlo).

        V každém časovém kroku se vnitřní klima pomalu přibližuje okolnímu prostředí
        a obsahuje drobné náhodné výkyvy, na které musí regulátory reagovat.
        """
        generator = rng or random
        noise_temp = generator.uniform(-0.4, 0.4)
        noise_hum = generator.uniform(-1.5, 1.0)
        noise_light = generator.uniform(-20.0, 20.0)

        # Postupné vyrovnávání s venkovním prostředím (tepelná výměna a větrání)
        self.temperature += (ambient_temp - self.temperature) * 0.12 + noise_temp
        self.humidity += (ambient_humidity - self.humidity) * 0.10 + noise_hum
        self.light += (ambient_light - self.light) * 0.15 + noise_light
        self.clamp()
