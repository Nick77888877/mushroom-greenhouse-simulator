"""Textová vizualizace skleníku a generování grafů vývoje prostředí."""

from pathlib import Path
from src.greenhouse import Greenhouse, SimulationStepRecord


def _progress_bar(percent: float, width: int = 20) -> str:
    """Vytvoří textový ukazatel průběhu (progress bar)."""
    clamped = max(0.0, min(100.0, percent))
    filled = int(round((clamped / 100.0) * width))
    return f"[{'#' * filled}{'-' * (width - filled)}] {clamped:5.1f} %"


def render_greenhouse_status(greenhouse: Greenhouse) -> str:
    """Sestaví přehlednou ASCII vizualizaci aktuálního stavu skleníku."""
    env = greenhouse.environment
    opt = greenhouse.mushroom.optimal_conditions
    reg_status = " | ".join(
        f"{reg.name}: {'ZAP' if reg.is_active else 'vyp'}"
        for reg in greenhouse.regulators
    )

    lines = [
        "=" * 68,
        f"  SKLENÍK PRO PĚSTOVÁNÍ HUB – {greenhouse.mushroom.name.upper()}",
        f"  ({greenhouse.mushroom.latin_name})",
        "=" * 68,
        f"  Teplota : {env.temperature:6.2f} °C  (cíl: {opt.temperature:5.1f} °C)",
        f"  Vlhkost : {env.humidity:6.2f} %   (cíl: {opt.humidity:5.1f} %)",
        f"  Světlo  : {env.light:6.1f} lx  (cíl: {opt.light:5.1f} lx)",
        "-" * 68,
        f"  Regulace: {reg_status}",
        "-" * 68,
        "  Pěstební plochy:",
    ]

    for bed in greenhouse.beds:
        bar = _progress_bar(bed.growth_progress)
        lines.append(
            f"   Záhon #{bed.bed_id}: {bar} | Zdraví: {bed.health:5.1f} % | {bed.current_stage}"
        )

    lines.extend([
        "-" * 68,
        f"  Odhadovaný celkový výnos: {greenhouse.total_estimated_yield_kg:.2f} kg",
        f"  Doporučení: {greenhouse.mushroom.get_cultivation_tip()}",
        "=" * 68,
    ])
    return "\n".join(lines)


def render_history_table(history: list[SimulationStepRecord], max_rows: int = 12) -> str:
    """Vrátí textovou tabulku vybraných kroků simulace."""
    if not history:
        return "Historie simulace je prázdná."

    # Pokud je kroků více než max_rows, vybereme rovnoměrně rozložené vzorky
    if len(history) > max_rows:
        indices = sorted({int(i * (len(history) - 1) / (max_rows - 1)) for i in range(max_rows)})
        sample = [history[i] for i in indices]
    else:
        sample = history

    header = (
        f"{'Krok':>4} | {'Teplota':>8} | {'Vlhkost':>8} | {'Světlo':>8} | "
        f"{'Růst':>7} | {'Zdraví':>7} | {'Aktivní regulace'}"
    )
    sep = "-" * len(header)
    rows = [header, sep]

    for rec in sample:
        active = ", ".join(rec.active_regulators) if rec.active_regulators else "žádná"
        rows.append(
            f"{rec.step:>4} | {rec.temperature:>6.2f}°C | {rec.humidity:>6.2f}% | "
            f"{rec.light:>6.0f}lx | {rec.avg_growth:>5.1f}% | {rec.avg_health:>5.1f}% | {active}"
        )
    return "\n".join(rows)


def plot_simulation_history(
    greenhouse: Greenhouse,
    output_path: Path | str = Path("output/simulation_report.png"),
    show: bool = False,
) -> Path | None:
    """Vykreslí grafy vývoje teploty, vlhkosti, světla a růstu hub v čase.

    Pokud není knihovna matplotlib nainstalována, vypíše upozornění a vrátí None.
    """
    history = greenhouse.history
    if not history:
        return None

    try:
        import matplotlib
        if not show:
            matplotlib.use("Agg")
        import matplotlib.pyplot as plt
    except ImportError:
        print("Upozornění: Knihovna 'matplotlib' není nainstalována, graf nebyl vygenerován.")
        return None

    steps = [r.step for r in history]
    temps = [r.temperature for r in history]
    hums = [r.humidity for r in history]
    lights = [r.light for r in history]
    growths = [r.avg_growth for r in history]
    healths = [r.avg_health for r in history]

    opt = greenhouse.mushroom.optimal_conditions

    fig, axes = plt.subplots(2, 2, figsize=(12, 8))
    fig.suptitle(
        f"Průběh simulace skleníku – {greenhouse.mushroom.name}",
        fontsize=14,
        fontweight="bold",
    )

    # 1. Teplota
    axes[0, 0].plot(steps, temps, color="#d9534f", linewidth=2, label="Aktuální teplota")
    axes[0, 0].axhline(opt.temperature, color="#333333", linestyle="--", label="Optimální teplota")
    axes[0, 0].set_title("Teplota vzduchu (°C)")
    axes[0, 0].set_xlabel("Časový krok (hodina)")
    axes[0, 0].set_ylabel("°C")
    axes[0, 0].grid(True, alpha=0.3)
    axes[0, 0].legend()

    # 2. Vlhkost
    axes[0, 1].plot(steps, hums, color="#0275d8", linewidth=2, label="Aktuální vlhkost")
    axes[0, 1].axhline(opt.humidity, color="#333333", linestyle="--", label="Optimální vlhkost")
    axes[0, 1].set_title("Relativní vlhkost (%)")
    axes[0, 1].set_xlabel("Časový krok (hodina)")
    axes[0, 1].set_ylabel("%")
    axes[0, 1].grid(True, alpha=0.3)
    axes[0, 1].legend()

    # 3. Osvětlení
    axes[1, 0].plot(steps, lights, color="#f0ad4e", linewidth=2, label="Intenzita světla")
    axes[1, 0].axhline(opt.light, color="#333333", linestyle="--", label="Optimální světlo")
    axes[1, 0].set_title("Osvětlení (lx)")
    axes[1, 0].set_xlabel("Časový krok (hodina)")
    axes[1, 0].set_ylabel("lux")
    axes[1, 0].grid(True, alpha=0.3)
    axes[1, 0].legend()

    # 4. Růst a zdraví hub
    axes[1, 1].plot(steps, growths, color="#5cb85c", linewidth=2, label="Růst (%)")
    axes[1, 1].plot(steps, healths, color="#5bc0de", linewidth=2, linestyle="-.", label="Zdraví (%)")
    axes[1, 1].set_title("Vývoj kultury hub (%)")
    axes[1, 1].set_xlabel("Časový krok (hodina)")
    axes[1, 1].set_ylabel("%")
    axes[1, 1].set_ylim(0, 105)
    axes[1, 1].grid(True, alpha=0.3)
    axes[1, 1].legend()

    plt.tight_layout()
    target_path = Path(output_path)
    target_path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(target_path, dpi=150)

    if show:
        plt.show()
    plt.close(fig)
    return target_path
