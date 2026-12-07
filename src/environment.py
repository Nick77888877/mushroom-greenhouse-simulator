"""Prostredi ve skleniku a optimalni podminky pro rust hub"""

from dataclasses import dataclass    # Jsem liny proto vyuziju dekorator dataclass pro automaticke generovani magickych funkce (__int__) a nasledne nemusim psat self.x=x
import random


@dataclass(frozen=True) # frozen=true => object nemeni, ne da se prepsat
class OptimalConditions:
    """Nemenna trida definujici optimalni podminky a tolerance pro druh houby"""

    temperature: float       # Optimální teplota ve °C
    humidity: float          # Optimální relativní vlhkost v %
    light: float             # Optimální intenzita osvětlení v luxech
    temp_tolerance: float = 2.5
    humidity_tolerance: float = 6.0
    light_tolerance: float = 150.0


@dataclass  # neni argument zamrazovani u dekoratoru => promenliva trida
class EnvironmentState:
    """Aktualni stav prostredi skleníku"""
    """V realne implementace musim sledovat aktualni stav sensoru, ale pro zjednoduseni zadavam vstupni parametry na pevno"""
    temperature: float = 20.0
    humidity: float = 60.0
    light: float = 200.0

    def __post_init__(self) -> None:  # __post_init__ je metoda, kterou dataclass automaticky zavolá hned po __init__, díky ní se při vytvoření okamžitě spustí self.clamp()
        self.clamp()

    def clamp(self) -> None:
        """Omezi hodnoty prostredi do fyzikale smysluplnych mezi"""
        self.temperature = round(self.temperature, 2) # round = zaokrouhlovani, v prubehu realn implementaci potreba zkountrolovat a najit optimalni velikost
        if self.temperature < -10.0:
            self.temperature = -10.0
        elif self.temperature > 50.0:
            self.temperature = 50.0
        self.humidity = round(self.humidity, 2)
        if self.humidity < 0.0:
            self.humidity = 0.0
        elif self.humidity > 100.0:
            self.humidity = 100.0
        self.humidity = round(self.humidity, 2)
        if self.humidity < 0.0:
            self.humidity = 0.0
        elif self.humidity > 100.0:
            self.humidity = 100.0

        self.light = round(self.light, 2)
        if self.light < 0.0:
            self.light = 0.0
        elif self.light > 5000.0:
            self.light = 5000.0
    """generace prirozene zmeny parametru napsano za pomoci IA"""
    def apply_natural_drift(
        self,
        ambient_temp: float = 15.0,
        ambient_humidity: float = 50.0,
        ambient_light: float = 100.0,
        rng: random.Random | None = None,  # random z importu podle cviceni da se zadat urcity seed podle ktereho bude vytvoreni pravidlo generace randomu
    ) -> None:
        """ V kazdem casovem kroku se vnitrni prostredi pomalu priblizuje okolnimu prostredi a obsahuje drobne nahodne vykyvy, na ktere musí regulatory reagovat"""
        generator = rng or random
        noise_temp = generator.uniform(-0.4, 0.4)
        noise_hum = generator.uniform(-1.5, 1.0)
        noise_light = generator.uniform(-20.0, 20.0)

        # Postupne vyrovnavani prostredi (tepelna vymena a vetrani)
        temp_diff = ambient_temp - self.temperature
        temp_change = temp_diff * 0.12
        self.temperature = self.temperature + temp_change + noise_temp

        humidity_diff = ambient_humidity - self.humidity
        humidity_change = humidity_diff * 0.10
        self.humidity = self.humidity + humidity_change + noise_hum

        light_diff = ambient_light - self.light
        light_change = light_diff * 0.15
        self.light = self.light + light_change + noise_light
        self.clamp()
