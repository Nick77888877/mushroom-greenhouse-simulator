"""Abstraktni a konkretni tridy hub demonstrujici abstrakci a dedicnost."""

from abc import ABC, abstractmethod # Abstract Base Classes
from src.environment import EnvironmentState, OptimalConditions


class Mushroom(ABC):
    """Abstraktni trida pro vsechny druhy hub, definuje spolecne rozhrani a zakladni logiku rustu. Konkretni druhy hub dedi z teto tridy a specifikuji sve vlastni optimalni podminky i citlivost na odchylky prostredi"""

    def __init__(self,name: str,latin_name: str,base_growth_rate: float,max_yield_kg: float,
    ) -> None:
        self._name = name
        self._latin_name = latin_name
        self._base_growth_rate = base_growth_rate
        self._max_yield_kg = max_yield_kg

    @property # dekorator ktery dovoluje pristupovat k tride jako k metode
    def name(self) -> str:
        """Cesky nazev druhu houby"""
        return self._name

    @property
    def latin_name(self) -> str:
        """Latinsky nazev druhu houby"""
        return self._latin_name

    @property
    def base_growth_rate(self) -> float:
        """Prirustek rustu v % za jeden časový krok pri idealnich podminkach, v realne implementace nastavit podle vysledku"""
        return self._base_growth_rate

    @property
    def max_yield_kg(self) -> float:
        """Maximalni mozny vynos z jedne pestebni plochy v kg"""
        return self._max_yield_kg

    @property
    @abstractmethod
    def optimal_conditions(self) -> OptimalConditions:
        """Vraci optimalni podminky prostredi pro dany druh houby"""

    @abstractmethod
    def get_cultivation_tip(self) -> str:
        """Vraci odborne doporuceni pro pestovani konkretniho druhu"""

    def evaluate_environment(self, env: EnvironmentState) -> float:
        """Vyhodnoti vhodnost aktualniho prostredi v rozsahu 0.0 (kriticke) az 1.0 (idealni).

        Pocita odchylku teploty, vlhkosti a svetla od optimalních hodnot
        """
        opt = self.optimal_conditions

        temp_score = self._axis_score(env.temperature, opt.temperature, opt.temp_tolerance)
        humidity_score = self._axis_score(env.humidity, opt.humidity, opt.humidity_tolerance)
        light_score = self._axis_score(env.light, opt.light, opt.light_tolerance)

        # Vlhkost a teplota mají pro houby vyssi vahu nez osvetleni (nasel jsem priblizne parametry na netu)
        weighted_score = 0.40 * temp_score + 0.45 * humidity_score + 0.15 * light_score
        if weighted_score < 0.0:
            weighted_score = 0.0
        elif weighted_score > 1.0:
            weighted_score = 1.0

        return round(weighted_score, 3)

    @staticmethod # def metodu ktera nepotrebuje pristup k instanci nebo samotne tride
    def _axis_score(actual: float, target: float, tolerance: float) -> float:

        diff = abs(actual - target) # Prevede odchylku jedne veliciny na skore 0–1
        if diff <= tolerance:
            return 1.0
        # Pokles skore mimo tolerancni pasmo az k nule pri 3nasobku tolerance
        penalty = (diff - tolerance) / (2.0 * tolerance)
        return max(0.0, 1.0 - penalty)

    def get_growth_stage(self, progress: float) -> str: # Vrati aktualni vyvojove faze houby podle procenta rustu

        if progress < 20.0:
            return "Prorůstání mycelia"
        if progress < 45.0:
            return "Tvorba primordií"
        if progress < 85.0:
            return "Růst plodnic"
        if progress < 100.0:
            return "Dozrávání před sklizní"
        return "Připraveno ke sklizni"

    def __str__(self) -> str: # magicka metoda str zajistuje spravne zobrazeni pri printu (nezobrazi se adressa ulozeni ale primo to co chci)
        opt = self.optimal_conditions
        return (
            f"{self.name} ({self.latin_name}) | " # f je prave na to zobrazeni
            f"T: {opt.temperature} °C, Vlhkost: {opt.humidity} %, Světlo: {opt.light} lx"
        )


class OysterMushroom(Mushroom):
    """Hliva ustricna"""

    _OPTIMAL = OptimalConditions(
        temperature=18.0,
        humidity=85.0,
        light=600.0,
        temp_tolerance=3.0,
        humidity_tolerance=7.0,
        light_tolerance=200.0,
    )

    def __init__(self) -> None:
        super().__init__( # super vraci odkaz na podickovskou tridu, takze __init__ se zavola pro mushrooms
            name="Hlíva ústřičná",
            latin_name="Pleurotus ostreatus",
            base_growth_rate=4.5,
            max_yield_kg=3.2,
        )

    @property
    def optimal_conditions(self) -> OptimalConditions:
        return self._OPTIMAL

    def get_cultivation_tip(self) -> str:
        return "Vyžaduje dostatek rozptýleného světla a pravidelné zvlhčování pro správný tvar klobouků"


class Shiitake(Mushroom):
    """Shiitake"""

    _OPTIMAL = OptimalConditions(
        temperature=20.0,
        humidity=80.0,
        light=400.0,
        temp_tolerance=2.5,
        humidity_tolerance=5.0,
        light_tolerance=150.0,
    )

    def __init__(self) -> None:
        super().__init__(
            name="Shiitake",
            latin_name="Lentinula edodes",
            base_growth_rate=3.4,
            max_yield_kg=2.6,
        )

    @property
    def optimal_conditions(self) -> OptimalConditions:
        return self._OPTIMAL

    def get_cultivation_tip(self) -> str:
        return "Udržujte stabilní teplotu kolem 20 °C a mírné osvětlení bez přímého přehřívání."


class Champignon(Mushroom):
    """Žampion dvouvýtrusý"""

    _OPTIMAL = OptimalConditions(
        temperature=16.0,
        humidity=88.0,
        light=50.0,
        temp_tolerance=2.0,
        humidity_tolerance=5.0,
        light_tolerance=60.0,
    )

    def __init__(self) -> None:
        super().__init__(
            name="Žampion dvouvýtrusý",
            latin_name="Agaricus bisporus",
            base_growth_rate=4.0,
            max_yield_kg=3.8,
        )

    @property
    def optimal_conditions(self) -> OptimalConditions:
        return self._OPTIMAL

    def get_cultivation_tip(self) -> str:
        return "Žampiony nepotřebují silné světlo; klíčová je nižší teplota a vysoká vlhkost."


class LionsMane(Mushroom):
    """Korálovec ježatý"""

    _OPTIMAL = OptimalConditions(
        temperature=19.0,
        humidity=90.0,
        light=500.0,
        temp_tolerance=2.0,
        humidity_tolerance=4.0,
        light_tolerance=150.0,
    )

    def __init__(self) -> None:
        super().__init__(
            name="Korálovec ježatý",
            latin_name="Hericium erinaceus",
            base_growth_rate=3.2,
            max_yield_kg=2.2,
        )

    @property
    def optimal_conditions(self) -> OptimalConditions:
        return self._OPTIMAL

    def get_cultivation_tip(self) -> str:
        return "Citlivý na vysychání – vlhkost nesmí dlouhodobě klesnout pod 85 %."


def get_available_species() -> dict[str, Mushroom]: # Vraci slovnik dostupnych instanci hub pro vyber v aplikaci
    species = [OysterMushroom(), Shiitake(), Champignon(), LionsMane()]
    result: dict[str, Mushroom] = {}

    for idx, mushroom in enumerate(species, start=1):  # enumerate slouzi k tomu abypri prochazini v seznamu  v for cyklu doslo k prirazeni idx a poradkoveho cisla
        result[str(idx)] = mushroom

    return result
