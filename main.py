"""Vstupni bod aplikace simulator pestovani hub ve skleniku"""

import argparse
from pathlib import Path
from src.greenhouse import Greenhouse
from src.mushrooms import Mushroom, get_available_species
from src.visualizer import (
    plot_simulation_history,
    render_greenhouse_status,
    render_history_table,
)


def choose_species_interactive() -> Mushroom:
    """Vyber druhu houby v terminalu"""
    species_map = get_available_species()
    print("\nDostupné druhy hub k pěstování:") # \n pro zapis na novy radek
    for key, mushroom in species_map.items(): # jako key je list od 1 do 4 pro vyber druhu pestlin
        print(f"  [{key}] {mushroom}")

    while True:
        choice = input("\nZadejte číslo druhu houby (výchozí 1): ").strip() or "1"
        if choice in species_map:
            return species_map[choice]
        print("Neplatná volba, zkuste to prosím znovu.")


def ask_steps_interactive() -> int:
    """Zadani poctu casovych kroku simulace."""
    while True:
        raw = input("Počet časových kroků simulace (výchozí 30): ").strip() or "30"
        if raw.isdigit() and int(raw) > 0:
            return int(raw)
        print("Zadejte prosím kladné celé číslo.")


def parse_args() -> argparse.Namespace:
    """Zpracovani argumentu + prirazovani"""
    parser = argparse.ArgumentParser(
        description="Simulátor pěstování hub ve skleníku s automatickou regulací."
    )
    parser.add_argument(
        "--species",
        type=str,
        default=None,
        help="Číslo druhu houby (1=Hlíva, 2=Shiitake, 3=Žampion, 4=Korálovec).",
    )
    parser.add_argument(
        "--steps",
        type=int,
        default=None,
        help="Počet časových kroků simulace.",
    )
    parser.add_argument(
        "--ambient-temp",
        type=float,
        default=14.0,
        help="Venkovní teplota ve °C (výchozí 14.0).",
    )
    parser.add_argument(
        "--ambient-humidity",
        type=float,
        default=50.0,
        help="Venkovní vlhkost v %% (výchozí 50.0).",
    )
    parser.add_argument(
        "--ambient-light",
        type=float,
        default=180.0,
        help="Venkovní osvětlení v lx (výchozí 180.0).",
    )
    parser.add_argument(
        "--no-plot",
        action="store_true",
        help="Přeskočí generování grafu pomocí matplotlib.",
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=Path("output/simulation_report.png"),
        help="Cesta pro uložení výstupního grafu.",
    )
    return parser.parse_args()


def main() -> None:
    """Hlavni funkce programu."""
    args = parse_args()
    species_map = get_available_species()

    if args.species is not None:
        if args.species not in species_map:
            raise SystemExit(f"Neznámý druh '{args.species}'. Vyberte 1–{len(species_map)}.")
        selected_mushroom = species_map[args.species]
        steps = args.steps if args.steps and args.steps > 0 else 30
    else:
        selected_mushroom = choose_species_interactive()
        steps = args.steps if args.steps and args.steps > 0 else ask_steps_interactive()

    greenhouse = Greenhouse(mushroom=selected_mushroom, num_beds=3)
    print(f"\nSpouštím simulaci pro druh: {selected_mushroom.name} ({steps} kroků)...\n")

    greenhouse.run(
        steps=steps,
        ambient_temp=args.ambient_temp,
        ambient_humidity=args.ambient_humidity,
        ambient_light=args.ambient_light,
    )

    print(render_greenhouse_status(greenhouse))
    print("\nPřehled průběhu simulace:")
    print(render_history_table(greenhouse.history))

    if not args.no_plot:
        saved_path = plot_simulation_history(greenhouse, output_path=args.output, show=False)
        if saved_path is not None:
            print(f"\nGraf vývoje prostředí byl uložen do: {saved_path}")


if __name__ == "__main__":
    main()
