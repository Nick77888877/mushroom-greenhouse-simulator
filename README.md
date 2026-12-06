# Simulátor pěstování hub ve skleníku

Python aplikace simulující automatizovaný skleník pro pěstování různých druhů hub. Uživatel si zvolí konkrétní druh houby a systém v časových krocích sleduje teplotu, relativní vlhkost a intenzitu osvětlení, vyhodnocuje odchylky od optimálních podmínek, spouští regulační zařízení a sleduje růst i výsledný výnos na pěstebních plochách.

## Klíčové OOP principy v projektu

- **Abstrakce**: Základní abstraktní třídy (`Mushroom`, `Sensor`, `Regulator`) definují společné rozhraní pomocí modulu `abc` (`ABC`, `@abstractmethod`). Přidání nového druhu houby nebo nového typu zařízení nevyžaduje úpravu jádra skleníku.
- **Dědičnost**: Konkrétní druhy hub (`OysterMushroom` – hlíva ústřičná, `Shiitake`, `Champignon` – žampion dvouvýtrusý, `LionsMane` – korálovec ježatý) dědí ze třídy `Mushroom` a definují vlastní optimální podmínky i doporučení.
- **Polymorfismus**: Skleník pracuje se všemi senzory a regulačními zařízeními jednotně přes společné metody (`sensor.read(...)`, `regulator.regulate(...)`). Každý regulátor (`Heater`, `Cooler`, `Humidifier`, `GrowLight`) reaguje na požadavek regulace vlastním způsobem.
- **Zapouzdření**: Stav prostředí, historie simulace, zdraví i postup růstu jsou chráněny a zpřístupněny prostřednictvím vlastností (`@property`) a řízených metod.

## Navigace v projektu

```text
mushroom-greenhouse-simulator/
├── main.py                         # Vstupní bod aplikace (interaktivní CLI i argumenty příkazové řádky)
├── requirements.txt                # Seznam volitelných závislostí (matplotlib, pytest)
├── README.md                       # Dokumentace projektu
├── src/
│   ├── __init__.py
│   ├── environment.py              # Datové třídy OptimalConditions a EnvironmentState (včetně přirozeného driftu)
│   ├── mushrooms.py                # Abstraktní třída Mushroom a konkrétní druhy hub
│   ├── sensors.py                  # Abstraktní třída Sensor + TemperatureSensor, HumiditySensor, LightSensor
│   ├── regulators.py               # Abstraktní třída Regulator + Heater, Cooler, Humidifier, GrowLight
│   ├── growing_bed.py              # Třída GrowingBed – sledování růstu, vývojových fází, zdraví a výnosu
│   ├── greenhouse.py               # Třída Greenhouse – orchestrace senzorů, regulace a časových kroků
│   └── visualizer.py               # Textová (ASCII) vizualizace skleníku a generování grafů (matplotlib)
└── tests/
    ├── __init__.py
    ├── test_mushrooms.py           # Testy dědičnosti a vyhodnocení podmínek hub
    ├── test_sensors_regulators.py  # Testy senzorů a polymorfismu regulačních zařízení
    └── test_greenhouse.py          # Integrační testy simulace a vizualizace
```

## Instalace

1. Naklonujte repozitář a přejděte do složky projektu:
   ```bash
   git clone <URL_VASEHO_REPOZITARE>
   cd mushroom-greenhouse-simulator
   ```

2. Vytvořte a aktivujte virtuální prostředí (doporučeno):
   ```bash
   python -m venv .venv
   # Windows (PowerShell):
   .venv\Scripts\Activate.ps1
   # Linux / macOS:
   source .venv/bin/activate
   ```

3. Nainstalujte závislosti (pro vykreslování grafů a `pytest`):
   ```bash
   pip install -r requirements.txt
   ```
   *(Jádro simulátoru i základní testy přes `unittest` fungují i bez externích knihoven.)*

## Spuštění

### Interaktivní režim
Spusťte aplikaci bez parametrů a vyberte si druh houby i počet kroků v terminálu:
```bash
python main.py
```

### Režim s parametry příkazové řádky
```bash
# Simulace hlívy ústřičné na 30 kroků s uložením grafu do output/simulation_report.png
python main.py --species 1 --steps 30

# Simulace žampionů v chladnějším venkovním prostředí bez generování grafu
python main.py --species 3 --steps 25 --ambient-temp 10 --no-plot
```

Dostupné druhy (`--species`):
- `1` – Hlíva ústřičná (*Pleurotus ostreatus*)
- `2` – Shiitake (*Lentinula edodes*)
- `3` – Žampion dvouvýtrusý (*Agaricus bisporus*)
- `4` – Korálovec ježatý (*Hericium erinaceus*)

## Spuštění testů

Testy lze spustit vestavěným modulem `unittest` nebo pomocí `pytest`:
```bash
python -m unittest discover -s tests -v
```
nebo:
```bash
pytest -v
```
