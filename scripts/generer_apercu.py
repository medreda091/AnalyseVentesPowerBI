# Génère un aperçu visuel des indicateurs à partir des données du projet.
# C'est un graphique Python (matplotlib) pour le README, pas une capture
# d'écran Power BI : le rapport Power BI se construit dans Power BI Desktop
# avec les requêtes et mesures du dossier powerbi.

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker

from valider_et_calculer import compute_kpis, load_tables

OUTPUT_PATH = Path(__file__).resolve().parent.parent / "apercu" / "apercu_indicateurs.png"
TEAL = "#0f766e"
TEAL_LIGHT = "#5fb3ab"
GREY = "#6b7280"


def euros_formatter(value, _position):
    if abs(value) >= 1000:
        return f"{value / 1000:.0f} k€"
    return f"{value:.0f} €"


def build_preview(kpis, output_path=OUTPUT_PATH):
    figure, axes = plt.subplots(2, 2, figsize=(13, 8))
    figure.suptitle(
        "NovaMaison — pilotage commercial sur 24 mois (données fictives)",
        fontsize=14, fontweight="bold",
    )

    # CA mensuel, 2024 et 2025 superposés pour lire la saisonnalité.
    months = list(range(1, 13))
    ca_2024 = [kpis["ca_mensuel"][f"2024-{month:02d}"] for month in months]
    ca_2025 = [kpis["ca_mensuel"][f"2025-{month:02d}"] for month in months]
    axis = axes[0][0]
    axis.bar([m - 0.2 for m in months], ca_2024, width=0.4, color=TEAL_LIGHT, label="2024")
    axis.bar([m + 0.2 for m in months], ca_2025, width=0.4, color=TEAL, label="2025")
    axis.set_title("Chiffre d'affaires mensuel HT")
    axis.set_xticks(months)
    axis.set_xticklabels(
        ["janv.", "févr.", "mars", "avr.", "mai", "juin",
         "juil.", "août", "sept.", "oct.", "nov.", "déc."],
        fontsize=8,
    )
    axis.yaxis.set_major_formatter(mticker.FuncFormatter(euros_formatter))
    axis.legend(frameon=False)
    axis.grid(axis="y", alpha=0.25)

    # CA par catégorie, trié décroissant.
    axis = axes[0][1]
    categories = list(kpis["ca_par_categorie"].keys())[::-1]
    values = [kpis["ca_par_categorie"][category] for category in categories]
    axis.barh(categories, values, color=TEAL)
    axis.set_title("Chiffre d'affaires par catégorie")
    axis.xaxis.set_major_formatter(mticker.FuncFormatter(euros_formatter))
    axis.grid(axis="x", alpha=0.25)

    # CA par magasin, canal en ligne inclus.
    axis = axes[1][0]
    stores = [name.replace("NovaMaison ", "") for name in kpis["ca_par_magasin"].keys()][::-1]
    values = list(kpis["ca_par_magasin"].values())[::-1]
    colors = [GREY if "en ligne" in name else TEAL for name in stores]
    axis.barh(stores, values, color=colors)
    axis.set_title("Chiffre d'affaires par magasin")
    axis.xaxis.set_major_formatter(mticker.FuncFormatter(euros_formatter))
    axis.grid(axis="x", alpha=0.25)
    axis.tick_params(labelsize=8)

    # Taux de retour par canal.
    axis = axes[1][1]
    channels = list(kpis["taux_retour_par_canal_pourcent"].keys())
    rates = [kpis["taux_retour_par_canal_pourcent"][channel] for channel in channels]
    bars = axis.bar(channels, rates, color=[TEAL, GREY][:len(channels)], width=0.5)
    axis.set_title("Taux de retour par canal (% des lignes)")
    axis.set_ylim(0, max(rates) * 1.25)
    axis.grid(axis="y", alpha=0.25)
    for bar, rate in zip(bars, rates):
        axis.text(bar.get_x() + bar.get_width() / 2, rate + 0.15,
                  f"{rate:.1f} %", ha="center", fontsize=10)

    figure.text(
        0.5, 0.01,
        "Aperçu généré en Python (matplotlib) à partir des mêmes données — "
        "ce n'est pas une capture Power BI.",
        ha="center", fontsize=9, color=GREY,
    )
    figure.tight_layout(rect=(0, 0.03, 1, 0.95))
    output_path.parent.mkdir(parents=True, exist_ok=True)
    figure.savefig(output_path, dpi=150)
    plt.close(figure)
    return output_path


if __name__ == "__main__":
    kpis = compute_kpis(load_tables())
    path = build_preview(kpis)
    print(f"Aperçu généré : {path}")
