"""Abstraktní a konkrétní třídy hub demonstrující abstrakci a dědičnost."""

from abc import ABC, abstractmethod
from src.environment import EnvironmentState, OptimalConditions


class Mushroom(ABC):
    """Abstraktní základní třída pro všechny druhy pěstovaných hub.

    Definuje společné rozhraní a základní logiku růstu. Konkrétní druhy hub
    dědí z této třídy a specifikují své vlastní optimální podmínky i citlivost
    na odchylky prostředí.
    """

    def __init__(
        self,
        name: str,
        latin_name: str,
        base_growth_rate: float,
        max_yield_kg: float,
    ) -> None:
        self._name = name
        self._latin_name = latin_name
        self._base_growth_rate = base_growth_rate
        self._max_yield_kg = max_yield_kg

    @property
    def name(self) -> str:
        """Český název druhu houby."""
        return self._name

    @property
    def latin_name(self) -> str:
        """Latinský název druhu houby."""
        return self._latin_name

    @property
    def base_growth_rate(self) -> float:
        """Základní přírůstek růstu v % za jeden časový krok při ideálních podmínkách."""
        return self._base_growth_rate

    @property
    def max_yield_kg(self) -> float:
        """Maximální možný výnos z jedné pěstební plochy v kilogramech."""
        return self._max_yield_kg

    @property
    @abstractmethod
    def optimal_conditions(self) -> OptimalConditions:
        """Vrací optimální podmínky prostředí pro daný druh houby."""

    @abstractmethod
    def get_cultivation_tip(self) -> str:
        """Vrací odborné doporučení pro pěstování konkrétního druhu."""

    def evaluate_environment(self, env: EnvironmentState) -> float:
        """Vyhodnotí vhodnost aktuálního prostředí v rozsahu 0.0 (kritické) až 1.0 (ideální).

        Počítá normalizovanou odchylku teploty, vlhkosti a světla od optimálních hodnot.
        """
        opt = self.optimal_conditions

        temp_score = self._axis_score(env.temperature, opt.temperature, opt.temp_tolerance)
        humidity_score = self._axis_score(env.humidity, opt.humidity, opt.humidity_tolerance)
        light_score = self._axis_score(env.light, opt.light, opt.light_tolerance)

        # Vlhkost a teplota mají pro houby vyšší váhu než osvětlení
        weighted_score = 0.40 * temp_score + 0.45 * humidity_score + 0.15 * light_score
        return round(max(0.0, min(1.0, weighted_score)), 3)

    @staticmethod
    def _axis_score(actual: float, target: float, tolerance: float) -> float:
        """Převede odchylku jedné veličiny na skóre 0.0–1.0."""
        diff = abs(actual - target)
        if diff <= tolerance:
            return 1.0
        # Lineární pokles skóre mimo toleranční pásmo až k nule při 3násobku tolerance
        penalty = (diff - tolerance) / (2.0 * tolerance)
        return max(0.0, 1.0 - penalty)

    def get_growth_stage(self, progress: float) -> str:
        """Vrátí textový popis aktuální vývojové fáze houby podle procenta růstu."""
        if progress < 20.0:
            return "Prorůstání mycelia"
        if progress < 45.0:
            return "Tvorba primordií (zárodků)"
        if progress < 85.0:
            return "Růst plodnic"
        if progress < 100.0:
            return "Dozrávání před sklizní"
        return "Připraveno ke sklizni"

    def __str__(self) -> str:
        opt = self.optimal_conditions
        return (
            f"{self.name} ({self.latin_name}) | "
            f"T: {opt.temperature} °C, Vlhkost: {opt.humidity} %, Světlo: {opt.light} lx"
        )


class OysterMushroom(Mushroom):
    """Hlíva ústřičná – odolný druh s rychlým růstem a vyšší potřebou světla."""

    _OPTIMAL = OptimalConditions(
        temperature=18.0,
        humidity=85.0,
        light=600.0,
        temp_tolerance=3.0,
        humidity_tolerance=7.0,
        light_tolerance=200.0,
    )

    def __init__(self) -> None:
        super().__init__(
            name="Hlíva ústřičná",
            latin_name="Pleurotus ostreatus",
            base_growth_rate=4.5,
            max_yield_kg=3.2,
        )

    @property
    def optimal_conditions(self) -> OptimalConditions:
        return self._OPTIMAL

    def get_cultivation_tip(self) -> str:
        return "Vyžaduje dostatek rozptýleného světla a pravidelné zvlhčování pro správný tvar klobouků."


class Shiitake(Mushroom):
    """Shiitake – aromatická houba citlivější na výkyvy teploty."""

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
    """Žampion dvouvýtrusý – preferuje chladnější prostředí a téměř úplnou tmu."""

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
    """Korálovec ježatý – náročná houba vyžadující velmi vysokou vlhkost."""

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


def get_available_species() -> dict[str, Mushroom]:
    """Vrací slovník dostupných instancí hub pro výběr v aplikaci."""
    species = [OysterMushroom(), Shiitake(), Champignon(), LionsMane()]
    return {str(idx): mushroom for idx, mushroom in enumerate(species, start=1)}
