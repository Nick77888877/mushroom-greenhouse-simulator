"""Hlavní třída skleníku orchestrující senzory, regulátory a pěstební plochy"""

from dataclasses import dataclass
import random
from src.environment import EnvironmentState
from src.growing_bed import GrowingBed
from src.mushrooms import Mushroom
from src.regulators import Cooler, GrowLight, Heater, Humidifier, Regulator
from src.sensors import HumiditySensor, LightSensor, Sensor, TemperatureSensor


@dataclass(frozen=True)
class SimulationStepRecord:
    """Zaznam stavu simulace v jednom časovem kroku"""

    step: int
    temperature: float
    humidity: float
    light: float
    target_temperature: float
    target_humidity: float
    target_light: float
    suitability: float
    avg_growth: float
    avg_health: float
    active_regulators: list[str]


class Greenhouse: #Sklenik pro automatizovane pestovani

    """Sdruzuje senzory, regulacni zarizeni a pestebni plochy,v kazdem casovem kroku meri prostredi, vyhodnocuje odchylky od optimalnich podminek zvoleneho druhu a spousti prislusnou regulaci"""

    def __init__(
        self,
        mushroom: Mushroom,
        num_beds: int = 3,
        initial_env: EnvironmentState | None = None,
        sensors: list[Sensor] | None = None,
        regulators: list[Regulator] | None = None,
        seed: int | None = 42,
    ) -> None:
        self._mushroom = mushroom
        self._environment = initial_env or EnvironmentState(
            temperature=14.0,
            humidity=55.0,
            light=120.0,
        )
        self._sensors: list[Sensor] = sensors or [
            TemperatureSensor(),
            HumiditySensor(),
            LightSensor(),
        ]
        self._regulators: list[Regulator] = regulators or [
            Heater(),
            Cooler(),
            Humidifier(),
            GrowLight(),
        ]
        self._beds: list[GrowingBed] = []
        for i in range(1, num_beds + 1):
            bed = GrowingBed(bed_id=i, mushroom=mushroom)
            self._beds.append(bed)

        self._rng = random.Random(seed)
        self._step_count = 0
        self._history: list[SimulationStepRecord] = []

    @property
    def mushroom(self) -> Mushroom:
        return self._mushroom

    @property
    def environment(self) -> EnvironmentState:
        return self._environment

    @property
    def sensors(self) -> list[Sensor]:
        return list(self._sensors)

    @property
    def regulators(self) -> list[Regulator]:
        return list(self._regulators)

    @property
    def beds(self) -> list[GrowingBed]:
        return list(self._beds)

    @property
    def history(self) -> list[SimulationStepRecord]:
        return list(self._history)

    @property
    def total_estimated_yield_kg(self) -> float:
        total_yield = 0.0
        for bed in self._beds:
            total_yield += bed.estimated_yield_kg

        return round(total_yield, 2)

    def select_mushroom(self, mushroom: Mushroom) -> None:
        """Zmeni pestovany druh houby a resetuje pestebni plochy"""
        self._mushroom = mushroom
        self._beds = [
            GrowingBed(bed_id=i, mushroom=mushroom)
            for i in range(1, len(self._beds) + 1)
        ]

    def step(
        self,
        ambient_temp: float = 15.0,
        ambient_humidity: float = 50.0,
        ambient_light: float = 150.0,
    ) -> SimulationStepRecord:
        """Provede jeden casovy krok simulace"""
        self._step_count += 1

        # 1. Prirozena zmena prostredi vlivem okoli
        self._environment.apply_natural_drift(
            ambient_temp=ambient_temp,
            ambient_humidity=ambient_humidity,
            ambient_light=ambient_light,
            rng=self._rng,
        )

        # 2. Sber dat ze vsech senzoru
        for sensor in self._sensors:
            sensor.read(self._environment, rng=self._rng)

        # 3. Regulace podminek podle optimalnich pozadavku
        target = self._mushroom.optimal_conditions
        active_names: list[str] = []
        for regulator in self._regulators:
            regulator.regulate(self._environment, target)
            if regulator.is_active:
                active_names.append(regulator.name)

        # 4. Aktualizace rustu a zdravi na vsech pestebnich plochach
        total_suitability = 0.0
        total_growth = 0.0
        total_health = 0.0

        for bed in self._beds:
            suitability = bed.update(self._environment)
            total_suitability += suitability
            total_growth += bed.growth_progress
            total_health += bed.health

        bed_count = len(self._beds)
        avg_suitability = round(total_suitability / bed_count, 3)
        avg_growth = round(total_growth / bed_count, 2)
        avg_health = round(total_health / bed_count, 2)

        record = SimulationStepRecord(
            step=self._step_count,
            temperature=self._environment.temperature,
            humidity=self._environment.humidity,
            light=self._environment.light,
            target_temperature=target.temperature,
            target_humidity=target.humidity,
            target_light=target.light,
            suitability=avg_suitability,
            avg_growth=avg_growth,
            avg_health=avg_health,
            active_regulators=active_names,
        )
        self._history.append(record)
        return record

    def run(
        self,
        steps: int,
        ambient_temp: float = 15.0,
        ambient_humidity: float = 50.0,
        ambient_light: float = 150.0,
    ) -> list[SimulationStepRecord]:
        """Spusti simulaci na zadany pocet casových kroku"""
        records: list[SimulationStepRecord] = []
        for _ in range(steps):
            records.append(self.step(ambient_temp, ambient_humidity, ambient_light))
        return records
