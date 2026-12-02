"""Abstraktní a konkrétní regulační zařízení demonstrující polymorfismus."""

from abc import ABC, abstractmethod
from src.environment import EnvironmentState, OptimalConditions


class Regulator(ABC):
    """Abstraktní rozhraní pro všechna regulační zařízení ve skleníku.

    Díky polymorfismu může skleník pracovat se všemi zařízeními jednotně
    přes metodu `regulate`, přičemž každé zařízení reaguje vlastním způsobem.
    """

    def __init__(self, name: str, max_power: float) -> None:
        self._name = name
        self._max_power = max_power
        self._is_active = False
        self._current_intensity = 0.0  # Rozsah 0.0 až 1.0

    @property
    def name(self) -> str:
        """Název regulačního zařízení."""
        return self._name

    @property
    def is_active(self) -> bool:
        """Udává, zda je zařízení v aktuálním kroku aktivní."""
        return self._is_active

    @property
    def current_intensity(self) -> float:
        """Aktuální výkon zařízení (0.0 = vypnuto, 1.0 = plný výkon)."""
        return self._current_intensity

    @abstractmethod
    def regulate(self, env: EnvironmentState, target: OptimalConditions) -> str:
        """Vyhodnotí stav prostředí vůči cílovým podmínkám a provede regulaci.

        Vrací stručný popis provedené akce pro logování a vizualizaci.
        """

    def _deactivate(self) -> str:
        """Uvede zařízení do pohotovostního stavu."""
        self._is_active = False
        self._current_intensity = 0.0
        return f"{self.name}: pohotovost"


class Heater(Regulator):
    """Topné těleso – zvyšuje teplotu ve skleníku, pokud klesne pod optimum."""

    def __init__(self, max_power: float = 2.5, deadband: float = 0.5) -> None:
        super().__init__(name="Topení", max_power=max_power)
        self._deadband = deadband

    def regulate(self, env: EnvironmentState, target: OptimalConditions) -> str:
        deficit = target.temperature - env.temperature
        if deficit <= self._deadband:
            return self._deactivate()

        # Proporcionální řízení výkonu podle velikosti odchylky
        intensity = min(1.0, deficit / 4.0)
        delta = self._max_power * intensity
        env.temperature += delta
        env.clamp()

        self._is_active = True
        self._current_intensity = round(intensity, 2)
        return f"{self.name}: +{delta:.2f} °C ({int(intensity * 100)} %)"


class Cooler(Regulator):
    """Chladicí a ventilační jednotka – snižuje teplotu při přehřátí."""

    def __init__(self, max_power: float = 2.5, deadband: float = 0.5) -> None:
        super().__init__(name="Chlazení", max_power=max_power)
        self._deadband = deadband

    def regulate(self, env: EnvironmentState, target: OptimalConditions) -> str:
        excess = env.temperature - target.temperature
        if excess <= self._deadband:
            return self._deactivate()

        intensity = min(1.0, excess / 4.0)
        delta = self._max_power * intensity
        env.temperature -= delta
        env.clamp()

        self._is_active = True
        self._current_intensity = round(intensity, 2)
        return f"{self.name}: -{delta:.2f} °C ({int(intensity * 100)} %)"


class Humidifier(Regulator):
    """Ultrazvukový zvlhčovač – zvyšuje relativní vlhkost vzduchu."""

    def __init__(self, max_power: float = 8.0, deadband: float = 1.5) -> None:
        super().__init__(name="Zvlhčovač", max_power=max_power)
        self._deadband = deadband

    def regulate(self, env: EnvironmentState, target: OptimalConditions) -> str:
        deficit = target.humidity - env.humidity
        if deficit <= self._deadband:
            return self._deactivate()

        intensity = min(1.0, deficit / 12.0)
        delta = self._max_power * intensity
        env.humidity += delta
        env.clamp()

        self._is_active = True
        self._current_intensity = round(intensity, 2)
        return f"{self.name}: +{delta:.1f} % ({int(intensity * 100)} %)"


class GrowLight(Regulator):
    """Pěstební LED osvětlení se stíněním – udržuje cílovou intenzitu světla."""

    def __init__(self, max_power: float = 250.0, deadband: float = 25.0) -> None:
        super().__init__(name="Osvětlení", max_power=max_power)
        self._deadband = deadband

    def regulate(self, env: EnvironmentState, target: OptimalConditions) -> str:
        diff = target.light - env.light
        if abs(diff) <= self._deadband:
            return self._deactivate()

        # Omezení změny na maximální výkon v jednom kroku
        step = max(-self._max_power, min(self._max_power, diff * 0.7))
        env.light += step
        env.clamp()

        self._is_active = True
        self._current_intensity = round(min(1.0, abs(step) / self._max_power), 2)
        sign = "+" if step >= 0 else ""
        action = "dosvícení" if step >= 0 else "stínění"
        return f"{self.name} ({action}): {sign}{step:.0f} lx"
