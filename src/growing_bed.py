"""Reprezentace pěstební plochy (záhonu) ve skleníku."""

from src.environment import EnvironmentState
from src.mushrooms import Mushroom


class GrowingBed:
    """Pěstební plocha osazená konkrétním druhem houby.

    Sleduje postup růstu (0–100 %), zdravotní stav kultury (0–100 %)
    a vypočítává očekávaný výnos podle historie podmínek prostředí.
    """

    def __init__(self, bed_id: int, mushroom: Mushroom) -> None:
        self._bed_id = bed_id
        self._mushroom = mushroom
        self._growth_progress = 0.0
        self._health = 100.0

    @property
    def bed_id(self) -> int:
        return self._bed_id

    @property
    def mushroom(self) -> Mushroom:
        return self._mushroom

    @property
    def growth_progress(self) -> float:
        return round(self._growth_progress, 2)

    @property
    def health(self) -> float:
        return round(self._health, 2)

    @property
    def is_harvest_ready(self) -> bool:
        return self._growth_progress >= 100.0

    @property
    def current_stage(self) -> str:
        return self._mushroom.get_growth_stage(self._growth_progress)

    @property
    def estimated_yield_kg(self) -> float:
        """Odhadovaný výnos závisí na aktuálním růstu a kondici (zdraví) hub."""
        return round(
            self._mushroom.max_yield_kg * (self._health / 100.0) * (self._growth_progress / 100.0),
            2,
        )

    def update(self, env: EnvironmentState) -> float:
        """Aktualizuje růst a zdraví hub na základě aktuálního stavu prostředí.

        Vrací vypočtené skóre vhodnosti prostředí (0.0–1.0).
        """
        suitability = self._mushroom.evaluate_environment(env)

        if not self.is_harvest_ready:
            # Růst je přímo úměrný vhodnosti prostředí i aktuálnímu zdraví kultury
            health_factor = 0.4 + 0.6 * (self._health / 100.0)
            growth_delta = self._mushroom.base_growth_rate * suitability * health_factor
            self._growth_progress = min(100.0, self._growth_progress + growth_delta)

        # Dlouhodobě nevhodné podmínky snižují zdraví a tím i výslednou úrodu
        if suitability < 0.6:
            stress = (0.6 - suitability) * 8.0
            self._health = max(10.0, self._health - stress)
        elif suitability >= 0.85 and self._health < 100.0:
            # Při stabilně dobrých podmínkách se kultura mírně zotavuje
            self._health = min(100.0, self._health + 0.5)

        return suitability
